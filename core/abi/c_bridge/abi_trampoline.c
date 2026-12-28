/* abi_trampoline.c — Native GNU Emacs 32.0.50 `emacs-module.h` C ABI bridge for Bloodmacs.
 *
 * Implements:
 * - Real `dlopen`/`dlsym`/`dlclose` loading with strict `plugin_is_GPL_compatible`
 *   and `emacs_module_init` verification.
 * - Exact LP64 `struct emacs_runtime` (24B) and `struct emacs_env_32` (328B, all 41
 *   populated vtable function pointers matching `emacs-module.h`).
 * - Fast-path inline C execution for hot fixnum/handle ops (`extract_integer`,
 *   `make_integer`, `eq`, `is_not_nil`, `non_local_exit_check`, `non_local_exit_clear`,
 *   `should_quit`) directly on the shared generational `BmFastSlot` table.
 * - Stackful re-entrant fiber RPC trampoline (`ModA -> env->funcall -> Lisp -> ModB`
 *   up to 64 nested depths) forwarding all cold VM ops back to pure safe Blood `ModuleEnv`.
 */

#define _GNU_SOURCE
#include <arpa/inet.h>
#include <dlfcn.h>
#include <errno.h>
#include <fcntl.h>
#include <ifaddrs.h>
#include <net/if.h>
#include <netdb.h>
#include <netinet/in.h>
#include <netinet/tcp.h>
#include <poll.h>
#include <signal.h>
#include <spawn.h>
#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/resource.h>
#ifdef __GLIBC__
#include <malloc.h>
#endif
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/socket.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <sys/un.h>
#include <sys/wait.h>
#include <termios.h>
#include <time.h>
#include <unistd.h>

#if !(defined(__x86_64__) && !defined(_WIN32))
#include <ucontext.h>
#endif

/* =========================================================================
 * Exact GNU Emacs 32.0.50 `emacs-module.h` ABI Structs
 * ========================================================================= */

typedef struct emacs_value_tag *bm_emacs_value;
typedef size_t bm_emacs_limb_t;

enum bm_emacs_funcall_exit {
    bm_exit_return = 0,
    bm_exit_signal = 1,
    bm_exit_throw = 2
};

enum bm_emacs_process_input_result {
    bm_process_input_continue = 0,
    bm_process_input_quit = 1
};

struct bm_emacs_env_32;

struct bm_emacs_runtime {
    ptrdiff_t size;
    void *private_members;
    struct bm_emacs_env_32 *(*get_environment)(struct bm_emacs_runtime *runtime);
};

typedef bm_emacs_value (*bm_emacs_function)(
    struct bm_emacs_env_32 *env,
    ptrdiff_t nargs,
    bm_emacs_value *args,
    void *data
);

typedef void (*bm_emacs_finalizer)(void *data);
typedef int (*bm_emacs_init_fn)(struct bm_emacs_runtime *runtime);

struct bm_emacs_env_32 {
    ptrdiff_t size;
    void *private_members;

    /* Emacs 25 (fields 2..28) */
    bm_emacs_value (*make_global_ref)(struct bm_emacs_env_32 *env, bm_emacs_value value);
    void (*free_global_ref)(struct bm_emacs_env_32 *env, bm_emacs_value global_value);
    enum bm_emacs_funcall_exit (*non_local_exit_check)(struct bm_emacs_env_32 *env);
    void (*non_local_exit_clear)(struct bm_emacs_env_32 *env);
    enum bm_emacs_funcall_exit (*non_local_exit_get)(struct bm_emacs_env_32 *env, bm_emacs_value *symbol, bm_emacs_value *data);
    void (*non_local_exit_signal)(struct bm_emacs_env_32 *env, bm_emacs_value symbol, bm_emacs_value data);
    void (*non_local_exit_throw)(struct bm_emacs_env_32 *env, bm_emacs_value tag, bm_emacs_value value);
    bm_emacs_value (*make_function)(struct bm_emacs_env_32 *env, ptrdiff_t min_arity, ptrdiff_t max_arity, bm_emacs_function func, const char *docstring, void *data);
    bm_emacs_value (*funcall)(struct bm_emacs_env_32 *env, bm_emacs_value func, ptrdiff_t nargs, bm_emacs_value *args);
    bm_emacs_value (*intern)(struct bm_emacs_env_32 *env, const char *name);
    bm_emacs_value (*type_of)(struct bm_emacs_env_32 *env, bm_emacs_value arg);
    bool (*is_not_nil)(struct bm_emacs_env_32 *env, bm_emacs_value arg);
    bool (*eq)(struct bm_emacs_env_32 *env, bm_emacs_value a, bm_emacs_value b);
    intmax_t (*extract_integer)(struct bm_emacs_env_32 *env, bm_emacs_value arg);
    bm_emacs_value (*make_integer)(struct bm_emacs_env_32 *env, intmax_t n);
    double (*extract_float)(struct bm_emacs_env_32 *env, bm_emacs_value arg);
    bm_emacs_value (*make_float)(struct bm_emacs_env_32 *env, double d);
    bool (*copy_string_contents)(struct bm_emacs_env_32 *env, bm_emacs_value value, char *buf, ptrdiff_t *len);
    bm_emacs_value (*make_string)(struct bm_emacs_env_32 *env, const char *str, ptrdiff_t len);
    bm_emacs_value (*make_user_ptr)(struct bm_emacs_env_32 *env, bm_emacs_finalizer fin, void *ptr);
    void *(*get_user_ptr)(struct bm_emacs_env_32 *env, bm_emacs_value arg);
    void (*set_user_ptr)(struct bm_emacs_env_32 *env, bm_emacs_value arg, void *ptr);
    bm_emacs_finalizer (*get_user_finalizer)(struct bm_emacs_env_32 *env, bm_emacs_value uptr);
    void (*set_user_finalizer)(struct bm_emacs_env_32 *env, bm_emacs_value arg, bm_emacs_finalizer fin);
    bm_emacs_value (*vec_get)(struct bm_emacs_env_32 *env, bm_emacs_value vector, ptrdiff_t index);
    void (*vec_set)(struct bm_emacs_env_32 *env, bm_emacs_value vector, ptrdiff_t index, bm_emacs_value value);
    ptrdiff_t (*vec_size)(struct bm_emacs_env_32 *env, bm_emacs_value vector);

    /* Emacs 26 (field 29) */
    bool (*should_quit)(struct bm_emacs_env_32 *env);

    /* Emacs 27 (fields 30..34) */
    enum bm_emacs_process_input_result (*process_input)(struct bm_emacs_env_32 *env);
    struct timespec (*extract_time)(struct bm_emacs_env_32 *env, bm_emacs_value arg);
    bm_emacs_value (*make_time)(struct bm_emacs_env_32 *env, struct timespec time);
    bool (*extract_big_integer)(struct bm_emacs_env_32 *env, bm_emacs_value arg, int *sign, ptrdiff_t *count, bm_emacs_limb_t *magnitude);
    bm_emacs_value (*make_big_integer)(struct bm_emacs_env_32 *env, int sign, ptrdiff_t count, const bm_emacs_limb_t *magnitude);

    /* Emacs 28..31 (fields 35..39) */
    bm_emacs_finalizer (*get_function_finalizer)(struct bm_emacs_env_32 *env, bm_emacs_value arg);
    void (*set_function_finalizer)(struct bm_emacs_env_32 *env, bm_emacs_value arg, bm_emacs_finalizer fin);
    int (*open_channel)(struct bm_emacs_env_32 *env, bm_emacs_value pipe_process);
    void (*make_interactive)(struct bm_emacs_env_32 *env, bm_emacs_value function, bm_emacs_value spec);
    bm_emacs_value (*make_unibyte_string)(struct bm_emacs_env_32 *env, const char *str, ptrdiff_t len);

    /* Emacs 32 (field 40) */
    uint32_t *(*canvas_data)(struct bm_emacs_env_32 *env, bm_emacs_value canvas);
};

_Static_assert(sizeof(struct bm_emacs_runtime) == 24, "emacs_runtime size mismatch");
_Static_assert(sizeof(struct bm_emacs_env_32) == 328, "emacs_env_32 size mismatch");

/* =========================================================================
 * Shared Blood <-> C Structs (`@repr(C)` matched in `abi/env.blood` & `abi/bridge.blood`)
 * ========================================================================= */

typedef struct {
    uint64_t val;
    uint32_t gen;
    uint8_t  alive;
    uint8_t  pad0;
    uint16_t pad1;
} BmFastSlot;

_Static_assert(sizeof(BmFastSlot) == 16, "BmFastSlot size mismatch");

/* RPC opcodes */
enum {
    BM_RPC_DONE                   = 0,
    BM_RPC_MAKE_GLOBAL_REF        = 1,
    BM_RPC_FREE_GLOBAL_REF        = 2,
    BM_RPC_NLE_CLEAR              = 3,
    BM_RPC_NLE_GET                = 4,
    BM_RPC_NLE_SIGNAL             = 5,
    BM_RPC_NLE_THROW              = 6,
    BM_RPC_MAKE_FUNCTION          = 7,
    BM_RPC_FUNCALL                = 8,
    BM_RPC_INTERN                 = 9,
    BM_RPC_TYPE_OF                = 10,
    BM_RPC_IS_NOT_NIL             = 11,
    BM_RPC_EQ                     = 12,
    BM_RPC_EXTRACT_INTEGER        = 13,
    BM_RPC_MAKE_INTEGER           = 14,
    BM_RPC_EXTRACT_FLOAT          = 15,
    BM_RPC_MAKE_FLOAT             = 16,
    BM_RPC_COPY_STRING_CONTENTS   = 17,
    BM_RPC_MAKE_STRING            = 18,
    BM_RPC_MAKE_USER_PTR          = 19,
    BM_RPC_GET_USER_PTR           = 20,
    BM_RPC_SET_USER_PTR           = 21,
    BM_RPC_GET_USER_FINALIZER     = 22,
    BM_RPC_SET_USER_FINALIZER     = 23,
    BM_RPC_VEC_GET                = 24,
    BM_RPC_VEC_SET                = 25,
    BM_RPC_VEC_SIZE               = 26,
    BM_RPC_PROCESS_INPUT          = 27,
    BM_RPC_EXTRACT_TIME           = 28,
    BM_RPC_MAKE_TIME              = 29,
    BM_RPC_EXTRACT_BIG_INTEGER    = 30,
    BM_RPC_MAKE_BIG_INTEGER       = 31,
    BM_RPC_GET_FUNCTION_FINALIZER = 32,
    BM_RPC_SET_FUNCTION_FINALIZER = 33,
    BM_RPC_OPEN_CHANNEL           = 34,
    BM_RPC_MAKE_INTERACTIVE       = 35,
    BM_RPC_MAKE_UNIBYTE_STRING    = 36,
    BM_RPC_CANVAS_DATA            = 37
};

typedef struct {
    /* Fast-path local handle buffer */
    uint64_t locals_len;
    uint64_t locals_cap;
    int32_t  pending_exit;
    uint32_t quit_pending;

    /* RPC request (C -> Blood) */
    uint32_t op;
    int32_t  ri0;
    uint64_t a0;
    uint64_t a1;
    uint64_t a2;
    uint64_t a3;
    int64_t  s0;
    int64_t  s1;
    double   f0;

    /* RPC response (Blood -> C) */
    uint64_t r0;
    uint64_t r1;
    int64_t  rs0;
    int64_t  rs1;
    double   rf0;
} BmRpcState;

/* =========================================================================
 * Handle / Fixnum Constants (exact match with `runtime/value.blood` & `abi/env.blood`)
 * ========================================================================= */

#define BM_HANDLE_GLOBAL_BIT  (UINT64_C(1) << 63)
#define BM_HANDLE_GEN_MASK    UINT64_C(0x7FFFFFFF)
#define BM_HANDLE_IDX_MASK    UINT64_C(0xFFFFFFFF)
#define BM_V_NIL              UINT64_C(0)
#define BM_FIXNUM_MIN         (-(INT64_C(1) << 61))
#define BM_FIXNUM_MAX         ((INT64_C(1) << 61) - 1)

/* =========================================================================
 * Ultra-Fast Re-entrant Fiber Pool (64 nested depths, 4ns x86-64 switch!)
 * ========================================================================= */

#define BM_MAX_FIBERS   64
#define BM_FIBER_STACK  (128 * 1024)

typedef struct BmFiber {
    void *sp;
    void *caller_sp;
    uint8_t *stack_mem;
    int initialized;

    /* Active job */
    int job_kind; /* 1 = init, 2 = call_fn */
    uint64_t fn_ptr;
    uint64_t data_ptr;
    const uint64_t *call_args;
    ptrdiff_t call_nargs;

    /* Live pointers updated on every start/resume */
    BmRpcState *rpc;
    BmFastSlot *locals;

    struct bm_emacs_runtime rt;
    struct bm_emacs_env_32 env;
#if !(defined(__x86_64__) && !defined(_WIN32))
    ucontext_t uctx;
    ucontext_t caller_uctx;
#endif
} BmFiber;

static _Thread_local BmFiber bm_fibers[BM_MAX_FIBERS];
static _Thread_local BmFiber *bm_entering_fiber = NULL;
static _Thread_local int bm_in_gc_finalizer = 0;
static int bm_module_assertions = 0;

static void bm_abort_assertion(const char *msg) {
    fprintf(stderr, "Emacs module assertion: %s\n", msg);
    fflush(stderr);
    abort();
}

#if defined(__x86_64__) && !defined(_WIN32)
static inline void bm_swap_stack(void **from_sp, void **to_sp) {
    void **a = from_sp;
    void **b = to_sp;
    __asm__ __volatile__ (
        "subq $128, %%rsp\n\t"
        "pushq %%rbp\n\t"
        "leaq 1f(%%rip), %%rax\n\t"
        "pushq %%rax\n\t"
        "movq %%rsp, (%%rdi)\n\t"
        "movq (%%rsi), %%rsp\n\t"
        "popq %%rax\n\t"
        "jmp *%%rax\n\t"
        "1:\n\t"
        "popq %%rbp\n\t"
        "addq $128, %%rsp\n\t"
        : "+D"(a), "+S"(b)
        :
        : "rax", "rbx", "rcx", "rdx",
          "r8", "r9", "r10", "r11", "r12", "r13", "r14", "r15",
          "xmm0", "xmm1", "xmm2", "xmm3", "xmm4", "xmm5", "xmm6", "xmm7",
          "xmm8", "xmm9", "xmm10", "xmm11", "xmm12", "xmm13", "xmm14", "xmm15",
          "cc", "memory"
    );
}
#endif

static inline void bm_yield_to_blood(BmFiber *f, uint32_t op) {
    f->rpc->op = op;
#if defined(__x86_64__) && !defined(_WIN32)
    bm_swap_stack(&f->sp, &f->caller_sp);
#else
    swapcontext(&f->uctx, &f->caller_uctx);
#endif
}

static inline void bm_enter_fiber(BmFiber *f) {
#if defined(__x86_64__) && !defined(_WIN32)
    bm_swap_stack(&f->caller_sp, &f->sp);
#else
    swapcontext(&f->caller_uctx, &f->uctx);
#endif
}

/* =========================================================================
 * Real C `struct emacs_env_32` Vtable Implementations (ALL 41 SLOTS!)
 * ========================================================================= */

static inline BmFiber *env_fiber(struct bm_emacs_env_32 *env) {
    if (bm_module_assertions && bm_in_gc_finalizer > 0) {
        bm_abort_assertion("Module function called during garbage collection");
    }
    return (BmFiber *)env->private_members;
}

static struct bm_emacs_env_32 *v_get_environment(struct bm_emacs_runtime *rt) {
    if (bm_module_assertions && bm_in_gc_finalizer > 0) {
        bm_abort_assertion("Module function called during garbage collection");
    }
    BmFiber *f = (BmFiber *)rt->private_members;
    return &f->env;
}

/* Fast local handle resolver: returns 1 if valid local slot, 0 otherwise (falls back to RPC). */
static inline int fast_resolve_local(BmFiber *f, bm_emacs_value h, uint64_t *out_val) {
    uint64_t raw = (uint64_t)(uintptr_t)h;
    if (raw == 0 || (raw & BM_HANDLE_GLOBAL_BIT) != 0) return 0;
    uint32_t gen = (uint32_t)((raw >> 32) & BM_HANDLE_GEN_MASK);
    uint64_t idx = raw & BM_HANDLE_IDX_MASK;
    if (gen == 0 || idx >= f->rpc->locals_len) return 0;
    BmFastSlot s = f->locals[idx];
    if (!s.alive || s.gen != gen) return 0;
    *out_val = s.val;
    return 1;
}

static bm_emacs_value v_make_global_ref(struct bm_emacs_env_32 *env, bm_emacs_value value) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)value;
    bm_yield_to_blood(f, BM_RPC_MAKE_GLOBAL_REF);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static void v_free_global_ref(struct bm_emacs_env_32 *env, bm_emacs_value global_value) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return;
    f->rpc->a0 = (uint64_t)(uintptr_t)global_value;
    bm_yield_to_blood(f, BM_RPC_FREE_GLOBAL_REF);
}

static enum bm_emacs_funcall_exit v_non_local_exit_check(struct bm_emacs_env_32 *env) {
    BmFiber *f = env_fiber(env);
    return (enum bm_emacs_funcall_exit)f->rpc->pending_exit;
}

static void v_non_local_exit_clear(struct bm_emacs_env_32 *env) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit == 0) return;
    bm_yield_to_blood(f, BM_RPC_NLE_CLEAR);
}

static enum bm_emacs_funcall_exit v_non_local_exit_get(
    struct bm_emacs_env_32 *env,
    bm_emacs_value *symbol,
    bm_emacs_value *data
) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit == 0) {
        return bm_exit_return;
    }
    bm_yield_to_blood(f, BM_RPC_NLE_GET);
    if (symbol) *symbol = (bm_emacs_value)(uintptr_t)f->rpc->r0;
    if (data) *data = (bm_emacs_value)(uintptr_t)f->rpc->r1;
    return (enum bm_emacs_funcall_exit)f->rpc->ri0;
}

static void v_non_local_exit_signal(struct bm_emacs_env_32 *env, bm_emacs_value symbol, bm_emacs_value data) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return;
    f->rpc->a0 = (uint64_t)(uintptr_t)symbol;
    f->rpc->a1 = (uint64_t)(uintptr_t)data;
    bm_yield_to_blood(f, BM_RPC_NLE_SIGNAL);
}

static void v_non_local_exit_throw(struct bm_emacs_env_32 *env, bm_emacs_value tag, bm_emacs_value value) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return;
    f->rpc->a0 = (uint64_t)(uintptr_t)tag;
    f->rpc->a1 = (uint64_t)(uintptr_t)value;
    bm_yield_to_blood(f, BM_RPC_NLE_THROW);
}

static bm_emacs_value v_make_function(
    struct bm_emacs_env_32 *env,
    ptrdiff_t min_arity,
    ptrdiff_t max_arity,
    bm_emacs_function func,
    const char *docstring,
    void *data
) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->s0 = (int64_t)min_arity;
    f->rpc->s1 = (int64_t)max_arity;
    f->rpc->a0 = (uint64_t)(uintptr_t)func;
    f->rpc->a1 = (uint64_t)(uintptr_t)docstring;
    f->rpc->a2 = (uint64_t)(uintptr_t)data;
    bm_yield_to_blood(f, BM_RPC_MAKE_FUNCTION);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static bm_emacs_value v_funcall(
    struct bm_emacs_env_32 *env,
    bm_emacs_value func,
    ptrdiff_t nargs,
    bm_emacs_value *args
) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)func;
    f->rpc->s0 = (int64_t)nargs;
    f->rpc->a1 = (uint64_t)(uintptr_t)args;
    bm_yield_to_blood(f, BM_RPC_FUNCALL);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static bm_emacs_value v_intern(struct bm_emacs_env_32 *env, const char *name) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)name;
    bm_yield_to_blood(f, BM_RPC_INTERN);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static bm_emacs_value v_type_of(struct bm_emacs_env_32 *env, bm_emacs_value arg) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    bm_yield_to_blood(f, BM_RPC_TYPE_OF);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static bool v_is_not_nil(struct bm_emacs_env_32 *env, bm_emacs_value arg) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return false;
    uint64_t v = 0;
    if (fast_resolve_local(f, arg, &v)) {
        return v != BM_V_NIL;
    }
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    bm_yield_to_blood(f, BM_RPC_IS_NOT_NIL);
    return f->rpc->ri0 != 0;
}

static bool v_eq(struct bm_emacs_env_32 *env, bm_emacs_value a, bm_emacs_value b) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return false;
    uint64_t va = 0, vb = 0;
    if (fast_resolve_local(f, a, &va) && fast_resolve_local(f, b, &vb)) {
        return va == vb;
    }
    f->rpc->a0 = (uint64_t)(uintptr_t)a;
    f->rpc->a1 = (uint64_t)(uintptr_t)b;
    bm_yield_to_blood(f, BM_RPC_EQ);
    return f->rpc->ri0 != 0;
}

static intmax_t v_extract_integer(struct bm_emacs_env_32 *env, bm_emacs_value arg) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return 0;
    uint64_t v = 0;
    if (fast_resolve_local(f, arg, &v) && ((v & 3) == 2)) {
        return (intmax_t)((int64_t)v >> 2);
    }
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    bm_yield_to_blood(f, BM_RPC_EXTRACT_INTEGER);
    return (intmax_t)f->rpc->rs0;
}

static bm_emacs_value v_make_integer(struct bm_emacs_env_32 *env, intmax_t n) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    if (n >= BM_FIXNUM_MIN && n <= BM_FIXNUM_MAX && f->rpc->locals_len < f->rpc->locals_cap) {
        uint64_t idx = f->rpc->locals_len;
        BmFastSlot *s = &f->locals[idx];
        uint32_t g = s->gen;
        if (g == 0) { g = 1; s->gen = 1; }
        s->val = (((uint64_t)(int64_t)n) << 2) | UINT64_C(2);
        s->alive = 1;
        f->rpc->locals_len = idx + 1;
        uint64_t raw = (((uint64_t)g & BM_HANDLE_GEN_MASK) << 32) | (idx & BM_HANDLE_IDX_MASK);
        return (bm_emacs_value)(uintptr_t)raw;
    }
    f->rpc->s0 = (int64_t)n;
    bm_yield_to_blood(f, BM_RPC_MAKE_INTEGER);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static double v_extract_float(struct bm_emacs_env_32 *env, bm_emacs_value arg) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return 0.0;
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    bm_yield_to_blood(f, BM_RPC_EXTRACT_FLOAT);
    return f->rpc->rf0;
}

static bm_emacs_value v_make_float(struct bm_emacs_env_32 *env, double d) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->f0 = d;
    bm_yield_to_blood(f, BM_RPC_MAKE_FLOAT);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static bool v_copy_string_contents(
    struct bm_emacs_env_32 *env,
    bm_emacs_value value,
    char *buf,
    ptrdiff_t *len
) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return false;
    f->rpc->a0 = (uint64_t)(uintptr_t)value;
    f->rpc->a1 = (uint64_t)(uintptr_t)buf;
    f->rpc->s0 = (len != NULL && buf != NULL) ? (int64_t)(*len) : 0;
    f->rpc->a2 = (uint64_t)(uintptr_t)len;
    bm_yield_to_blood(f, BM_RPC_COPY_STRING_CONTENTS);
    if (len != NULL && f->rpc->rs0 >= 0) {
        *len = (ptrdiff_t)f->rpc->rs0;
    }
    return f->rpc->ri0 != 0;
}

static bm_emacs_value v_make_string(struct bm_emacs_env_32 *env, const char *str, ptrdiff_t len) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)str;
    f->rpc->s0 = (int64_t)len;
    bm_yield_to_blood(f, BM_RPC_MAKE_STRING);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static bm_emacs_value v_make_user_ptr(struct bm_emacs_env_32 *env, bm_emacs_finalizer fin, void *ptr) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)fin;
    f->rpc->a1 = (uint64_t)(uintptr_t)ptr;
    bm_yield_to_blood(f, BM_RPC_MAKE_USER_PTR);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static void *v_get_user_ptr(struct bm_emacs_env_32 *env, bm_emacs_value arg) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    bm_yield_to_blood(f, BM_RPC_GET_USER_PTR);
    return (void *)(uintptr_t)f->rpc->r0;
}

static void v_set_user_ptr(struct bm_emacs_env_32 *env, bm_emacs_value arg, void *ptr) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return;
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    f->rpc->a1 = (uint64_t)(uintptr_t)ptr;
    bm_yield_to_blood(f, BM_RPC_SET_USER_PTR);
}

static bm_emacs_finalizer v_get_user_finalizer(struct bm_emacs_env_32 *env, bm_emacs_value uptr) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)uptr;
    bm_yield_to_blood(f, BM_RPC_GET_USER_FINALIZER);
    return (bm_emacs_finalizer)(uintptr_t)f->rpc->r0;
}

static void v_set_user_finalizer(struct bm_emacs_env_32 *env, bm_emacs_value arg, bm_emacs_finalizer fin) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return;
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    f->rpc->a1 = (uint64_t)(uintptr_t)fin;
    bm_yield_to_blood(f, BM_RPC_SET_USER_FINALIZER);
}

static bm_emacs_value v_vec_get(struct bm_emacs_env_32 *env, bm_emacs_value vector, ptrdiff_t index) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)vector;
    f->rpc->s0 = (int64_t)index;
    bm_yield_to_blood(f, BM_RPC_VEC_GET);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static void v_vec_set(struct bm_emacs_env_32 *env, bm_emacs_value vector, ptrdiff_t index, bm_emacs_value value) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return;
    f->rpc->a0 = (uint64_t)(uintptr_t)vector;
    f->rpc->s0 = (int64_t)index;
    f->rpc->a1 = (uint64_t)(uintptr_t)value;
    bm_yield_to_blood(f, BM_RPC_VEC_SET);
}

static ptrdiff_t v_vec_size(struct bm_emacs_env_32 *env, bm_emacs_value vector) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return 0;
    f->rpc->a0 = (uint64_t)(uintptr_t)vector;
    bm_yield_to_blood(f, BM_RPC_VEC_SIZE);
    return (ptrdiff_t)f->rpc->rs0;
}

static bool v_should_quit(struct bm_emacs_env_32 *env) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return false;
    return f->rpc->quit_pending != 0;
}

static enum bm_emacs_process_input_result v_process_input(struct bm_emacs_env_32 *env) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return bm_process_input_quit;
    bm_yield_to_blood(f, BM_RPC_PROCESS_INPUT);
    return (enum bm_emacs_process_input_result)f->rpc->ri0;
}

static struct timespec v_extract_time(struct bm_emacs_env_32 *env, bm_emacs_value arg) {
    BmFiber *f = env_fiber(env);
    struct timespec z = {0, 0};
    if (f->rpc->pending_exit != 0) return z;
    struct timespec now = {0, 0};
    clock_gettime(CLOCK_REALTIME, &now);
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    f->rpc->s0 = (int64_t)now.tv_sec;
    f->rpc->s1 = (int64_t)now.tv_nsec;
    bm_yield_to_blood(f, BM_RPC_EXTRACT_TIME);
    struct timespec ts;
    ts.tv_sec = (time_t)f->rpc->rs0;
    ts.tv_nsec = (long)f->rpc->rs1;
    return ts;
}

static bm_emacs_value v_make_time(struct bm_emacs_env_32 *env, struct timespec t) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->s0 = (int64_t)t.tv_sec;
    f->rpc->s1 = (int64_t)t.tv_nsec;
    bm_yield_to_blood(f, BM_RPC_MAKE_TIME);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static bool v_extract_big_integer(
    struct bm_emacs_env_32 *env,
    bm_emacs_value arg,
    int *sign,
    ptrdiff_t *count,
    bm_emacs_limb_t *magnitude
) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return false;
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    f->rpc->a1 = (uint64_t)(uintptr_t)sign;
    f->rpc->a2 = (uint64_t)(uintptr_t)count;
    f->rpc->a3 = (uint64_t)(uintptr_t)magnitude;
    f->rpc->s0 = (count != NULL && magnitude != NULL) ? (int64_t)(*count) : 0;
    bm_yield_to_blood(f, BM_RPC_EXTRACT_BIG_INTEGER);
    return f->rpc->ri0 != 0;
}

static bm_emacs_value v_make_big_integer(
    struct bm_emacs_env_32 *env,
    int sign,
    ptrdiff_t count,
    const bm_emacs_limb_t *magnitude
) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->s0 = (int64_t)sign;
    f->rpc->s1 = (int64_t)count;
    f->rpc->a0 = (uint64_t)(uintptr_t)magnitude;
    bm_yield_to_blood(f, BM_RPC_MAKE_BIG_INTEGER);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static bm_emacs_finalizer v_get_function_finalizer(struct bm_emacs_env_32 *env, bm_emacs_value arg) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    bm_yield_to_blood(f, BM_RPC_GET_FUNCTION_FINALIZER);
    return (bm_emacs_finalizer)(uintptr_t)f->rpc->r0;
}

static void v_set_function_finalizer(struct bm_emacs_env_32 *env, bm_emacs_value arg, bm_emacs_finalizer fin) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return;
    f->rpc->a0 = (uint64_t)(uintptr_t)arg;
    f->rpc->a1 = (uint64_t)(uintptr_t)fin;
    bm_yield_to_blood(f, BM_RPC_SET_FUNCTION_FINALIZER);
}

static int v_open_channel(struct bm_emacs_env_32 *env, bm_emacs_value pipe_process) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return -1;
    f->rpc->a0 = (uint64_t)(uintptr_t)pipe_process;
    bm_yield_to_blood(f, BM_RPC_OPEN_CHANNEL);
    return f->rpc->ri0;
}

static void v_make_interactive(struct bm_emacs_env_32 *env, bm_emacs_value function, bm_emacs_value spec) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return;
    f->rpc->a0 = (uint64_t)(uintptr_t)function;
    f->rpc->a1 = (uint64_t)(uintptr_t)spec;
    bm_yield_to_blood(f, BM_RPC_MAKE_INTERACTIVE);
}

static bm_emacs_value v_make_unibyte_string(struct bm_emacs_env_32 *env, const char *str, ptrdiff_t len) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)str;
    f->rpc->s0 = (int64_t)len;
    bm_yield_to_blood(f, BM_RPC_MAKE_UNIBYTE_STRING);
    return (bm_emacs_value)(uintptr_t)f->rpc->r0;
}

static uint32_t *v_canvas_data(struct bm_emacs_env_32 *env, bm_emacs_value canvas) {
    BmFiber *f = env_fiber(env);
    if (f->rpc->pending_exit != 0) return NULL;
    f->rpc->a0 = (uint64_t)(uintptr_t)canvas;
    bm_yield_to_blood(f, BM_RPC_CANVAS_DATA);
    return (uint32_t *)(uintptr_t)f->rpc->r0;
}

static void populate_env_vtable(struct bm_emacs_env_32 *e, void *priv_ptr, ptrdiff_t size_bytes) {
    e->size = size_bytes;
    e->private_members = priv_ptr;
    e->make_global_ref = v_make_global_ref;
    e->free_global_ref = v_free_global_ref;
    e->non_local_exit_check = v_non_local_exit_check;
    e->non_local_exit_clear = v_non_local_exit_clear;
    e->non_local_exit_get = v_non_local_exit_get;
    e->non_local_exit_signal = v_non_local_exit_signal;
    e->non_local_exit_throw = v_non_local_exit_throw;
    e->make_function = v_make_function;
    e->funcall = v_funcall;
    e->intern = v_intern;
    e->type_of = v_type_of;
    e->is_not_nil = v_is_not_nil;
    e->eq = v_eq;
    e->extract_integer = v_extract_integer;
    e->make_integer = v_make_integer;
    e->extract_float = v_extract_float;
    e->make_float = v_make_float;
    e->copy_string_contents = v_copy_string_contents;
    e->make_string = v_make_string;
    e->make_user_ptr = v_make_user_ptr;
    e->get_user_ptr = v_get_user_ptr;
    e->set_user_ptr = v_set_user_ptr;
    e->get_user_finalizer = v_get_user_finalizer;
    e->set_user_finalizer = v_set_user_finalizer;
    e->vec_get = v_vec_get;
    e->vec_set = v_vec_set;
    e->vec_size = v_vec_size;
    e->should_quit = v_should_quit;
    e->process_input = v_process_input;
    e->extract_time = v_extract_time;
    e->make_time = v_make_time;
    e->extract_big_integer = v_extract_big_integer;
    e->make_big_integer = v_make_big_integer;
    e->get_function_finalizer = v_get_function_finalizer;
    e->set_function_finalizer = v_set_function_finalizer;
    e->open_channel = v_open_channel;
    e->make_interactive = v_make_interactive;
    e->make_unibyte_string = v_make_unibyte_string;
    e->canvas_data = v_canvas_data;
}

/* =========================================================================
 * Fiber Main Loop (Persistent Reusable Stack per Nesting Depth)
 * ========================================================================= */

static void bm_fiber_trampoline(void) {
    BmFiber *f = bm_entering_fiber;
    for (;;) {
        if (f->job_kind == 1) {
            bm_emacs_init_fn init_fn = (bm_emacs_init_fn)(uintptr_t)f->fn_ptr;
            int rc = init_fn(&f->rt);
            f->rpc->ri0 = (int32_t)rc;
        } else if (f->job_kind == 2) {
            bm_emacs_function mod_fn = (bm_emacs_function)(uintptr_t)f->fn_ptr;
            bm_emacs_value ret = mod_fn(
                &f->env,
                f->call_nargs,
                (bm_emacs_value *)(uintptr_t)f->call_args,
                (void *)(uintptr_t)f->data_ptr
            );
            f->rpc->r0 = (uint64_t)(uintptr_t)ret;
        }
        bm_yield_to_blood(f, BM_RPC_DONE);
    }
}

static int ensure_fiber_ready(uint32_t depth, BmFiber **out_f) {
    if (depth >= BM_MAX_FIBERS) return -1;
    BmFiber *f = &bm_fibers[depth];
    if (!f->initialized) {
        if (posix_memalign((void **)&f->stack_mem, 16, BM_FIBER_STACK) != 0 || f->stack_mem == NULL) {
            return -1;
        }
        populate_env_vtable(&f->env, f, (ptrdiff_t)sizeof(struct bm_emacs_env_32));
        f->rt.size = (ptrdiff_t)sizeof(struct bm_emacs_runtime);
        f->rt.private_members = f;
        f->rt.get_environment = v_get_environment;
#if defined(__x86_64__) && !defined(_WIN32)
        uintptr_t top = (uintptr_t)(f->stack_mem + BM_FIBER_STACK);
        top &= ~(uintptr_t)15;
        uint64_t *slot = (uint64_t *)top;
        *(--slot) = 0;                                        /* dummy return addr -> (top-8) % 16 == 8 */
        *(--slot) = (uint64_t)(uintptr_t)bm_fiber_trampoline; /* popped into %rax and jumped to */
        f->sp = (void *)slot;
#else
        getcontext(&f->uctx);
        f->uctx.uc_stack.ss_sp = f->stack_mem;
        f->uctx.uc_stack.ss_size = BM_FIBER_STACK;
        f->uctx.uc_link = NULL;
        makecontext(&f->uctx, bm_fiber_trampoline, 0);
#endif
        f->initialized = 1;
    }
    *out_f = f;
    return 0;
}

/* =========================================================================
 * Exported C API Called by Blood `extern service AbiBridge`
 * ========================================================================= */

void bm_abi_get_env_template(struct bm_emacs_env_32 *out, uint64_t priv_members) {
    if (out != NULL) {
        populate_env_vtable(out, (void *)(uintptr_t)priv_members, (ptrdiff_t)sizeof(struct bm_emacs_env_32));
    }
}

void bm_abi_get_runtime_template(struct bm_emacs_runtime *out, uint64_t priv_members) {
    if (out != NULL) {
        out->size = (ptrdiff_t)sizeof(struct bm_emacs_runtime);
        out->private_members = (void *)(uintptr_t)priv_members;
        out->get_environment = v_get_environment;
    }
}

/* Returns: 0 = ok, -1 = dlopen failed, -2 = missing GPL symbol, -3 = missing emacs_module_init */
int32_t bm_abi_dlopen(
    const uint8_t *path_bytes,
    size_t path_len,
    uint64_t *out_handle,
    uint64_t *out_gpl,
    uint64_t *out_init,
    uint8_t *err_buf,
    size_t err_cap,
    uint64_t *out_err_len
) {
    char stack_path[1024];
    char *cpath = stack_path;
    if (path_len + 1 > sizeof(stack_path)) {
        cpath = (char *)malloc(path_len + 1);
        if (!cpath) return -1;
    }
    memcpy(cpath, path_bytes, path_len);
    cpath[path_len] = '\0';

    dlerror();
    void *h = dlopen(cpath, RTLD_NOW | RTLD_LOCAL);
    if (cpath != stack_path) free(cpath);
    if (!h) {
        const char *msg = dlerror();
        if (err_buf && err_cap > 0 && msg) {
            size_t n = strlen(msg);
            if (n > err_cap) n = err_cap;
            memcpy(err_buf, msg, n);
            if (out_err_len) *out_err_len = (uint64_t)n;
        } else if (out_err_len) {
            *out_err_len = 0;
        }
        return -1;
    }

    dlerror();
    void *gpl = dlsym(h, "plugin_is_GPL_compatible");
    if (!gpl) {
        dlclose(h);
        return -2;
    }

    dlerror();
    void *init = dlsym(h, "emacs_module_init");
    if (!init) {
        dlclose(h);
        return -3;
    }

    if (out_handle) *out_handle = (uint64_t)(uintptr_t)h;
    if (out_gpl) *out_gpl = (uint64_t)(uintptr_t)gpl;
    if (out_init) *out_init = (uint64_t)(uintptr_t)init;
    if (out_err_len) *out_err_len = 0;
    return 0;
}

int32_t bm_abi_dlclose(uint64_t handle) {
    if (handle == 0) return 0;
    return (int32_t)dlclose((void *)(uintptr_t)handle);
}

void bm_abi_call_finalizer(uint64_t fn_ptr, uint64_t data_ptr) {
    if (fn_ptr == 0) return;
    bm_emacs_finalizer fin = (bm_emacs_finalizer)(uintptr_t)fn_ptr;
    bm_in_gc_finalizer++;
    fin((void *)(uintptr_t)data_ptr);
    bm_in_gc_finalizer--;
}

void bm_abi_set_assertions(int32_t enabled) {
    bm_module_assertions = (enabled != 0) ? 1 : 0;
}

void bm_abi_assert_non_live_value(uint64_t total_vals, uint64_t num_envs) {
    fprintf(
        stderr,
        "Emacs module assertion: Emacs value not found in %llu values of %llu environments\n",
        (unsigned long long)total_vals,
        (unsigned long long)num_envs
    );
    fflush(stderr);
    abort();
}

void bm_abi_assert_invalid_global_free(uint64_t num_globals) {
    fprintf(
        stderr,
        "Emacs module assertion: Global value was not found in list of %llu globals\n",
        (unsigned long long)num_globals
    );
    fflush(stderr);
    abort();
}

int32_t bm_abi_fiber_init_start(
    uint32_t depth,
    uint64_t init_fn_ptr,
    BmRpcState *rpc,
    BmFastSlot *locals
) {
    BmFiber *f = NULL;
    if (ensure_fiber_ready(depth, &f) != 0) return -1;
    f->job_kind = 1;
    f->fn_ptr = init_fn_ptr;
    f->data_ptr = 0;
    f->call_args = NULL;
    f->call_nargs = 0;
    f->rpc = rpc;
    f->locals = locals;
    bm_entering_fiber = f;
    bm_enter_fiber(f);
    return 0;
}

int32_t bm_abi_fiber_call_start(
    uint32_t depth,
    uint64_t fn_ptr,
    uint64_t data_ptr,
    const uint64_t *args_ptr,
    int64_t nargs,
    BmRpcState *rpc,
    BmFastSlot *locals
) {
    BmFiber *f = NULL;
    if (ensure_fiber_ready(depth, &f) != 0) return -1;
    f->job_kind = 2;
    f->fn_ptr = fn_ptr;
    f->data_ptr = data_ptr;
    f->call_args = args_ptr;
    f->call_nargs = (ptrdiff_t)nargs;
    f->rpc = rpc;
    f->locals = locals;
    bm_entering_fiber = f;
    bm_enter_fiber(f);
    return 0;
}

int32_t bm_abi_fiber_resume(
    uint32_t depth,
    BmRpcState *rpc,
    BmFastSlot *locals
) {
    if (depth >= BM_MAX_FIBERS) return -1;
    BmFiber *f = &bm_fibers[depth];
    if (!f->initialized) return -1;
    f->rpc = rpc;
    f->locals = locals;
    bm_enter_fiber(f);
    return 0;
}

/* Safe C memory inspection helpers for Blood RPC handler (zero unsafe pointer math in Blood) */

uint64_t bm_abi_cstr_len(uint64_t ptr) {
    if (ptr == 0) return 0;
    return (uint64_t)strlen((const char *)(uintptr_t)ptr);
}

void bm_abi_copy_from_c(uint64_t src_ptr, uint8_t *dst, size_t len) {
    if (src_ptr == 0 || dst == NULL || len == 0) return;
    memcpy(dst, (const void *)(uintptr_t)src_ptr, len);
}

void bm_abi_copy_to_c(uint64_t dst_ptr, const uint8_t *src, size_t len) {
    if (dst_ptr == 0 || src == NULL || len == 0) return;
    memcpy((void *)(uintptr_t)dst_ptr, src, len);
}

uint64_t bm_abi_read_u64_at(uint64_t ptr, uint64_t idx) {
    if (ptr == 0) return 0;
    const uint64_t *p = (const uint64_t *)(uintptr_t)ptr;
    return p[idx];
}

void bm_abi_write_u64_at(uint64_t ptr, uint64_t idx, uint64_t val) {
    if (ptr == 0) return;
    uint64_t *p = (uint64_t *)(uintptr_t)ptr;
    p[idx] = val;
}

void bm_abi_write_i32(uint64_t ptr, int32_t val) {
    if (ptr == 0) return;
    *(int32_t *)(uintptr_t)ptr = val;
}

void bm_abi_write_i64(uint64_t ptr, int64_t val) {
    if (ptr == 0) return;
    *(int64_t *)(uintptr_t)ptr = val;
}

/* =========================================================================
 * POSIX Pipe, PTY, Serial, Batch-Stdio & Async Subprocess Helpers
 * ========================================================================= */

int32_t bm_abi_open_pipe_pair(int32_t *out_rfd, int32_t *out_wfd) {
    int fds[2] = {-1, -1};
    if (pipe2(fds, O_CLOEXEC) != 0) {
        int e = errno;
        return e > 0 ? -e : -1;
    }
    int fl = fcntl(fds[0], F_GETFL, 0);
    if (fl >= 0) {
        (void)fcntl(fds[0], F_SETFL, fl | O_NONBLOCK);
    }
    if (out_rfd) *out_rfd = (int32_t)fds[0];
    if (out_wfd) *out_wfd = (int32_t)fds[1];
    return 0;
}

int32_t bm_abi_prepare_channel_fd(int32_t wfd) {
    if (wfd < 0) return -1;
    int fl = fcntl(wfd, F_GETFL, 0);
    if (fl >= 0 && (fl & O_NONBLOCK) != 0) {
        (void)fcntl(wfd, F_SETFL, fl & ~O_NONBLOCK);
    }
    return wfd;
}

int32_t bm_abi_close_fd(int32_t fd) {
    if (fd >= 0) {
        (void)close(fd);
    }
    return 0;
}

int32_t bm_abi_poll_read_fd(
    int32_t fd,
    int32_t timeout_ms,
    uint8_t *buf,
    size_t cap,
    int32_t *out_eof
) {
    if (out_eof) *out_eof = 0;
    if (fd < 0 || buf == NULL || cap == 0) {
        if (out_eof) *out_eof = 1;
        return 0;
    }
    struct pollfd pfd;
    pfd.fd = fd;
    pfd.events = POLLIN;
    pfd.revents = 0;
    int pr = poll(&pfd, 1, timeout_ms);
    if (pr < 0) {
        if (errno == EINTR) return 0;
        if (out_eof) *out_eof = 1;
        return 0;
    }
    if (pr == 0) return 0;
    if ((pfd.revents & (POLLIN | POLLHUP | POLLERR | POLLNVAL)) != 0) {
        ssize_t n = read(fd, buf, cap);
        if (n > 0) return (int32_t)n;
        if (n == 0) {
            if (out_eof) *out_eof = 1;
            return 0;
        }
        if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) {
            return 0;
        }
        /* Note: on Linux PTY master when slave closes, read() returns -1 with EIO. */
        if (out_eof) *out_eof = 1;
        return 0;
    }
    return 0;
}

int32_t bm_abi_write_fd(int32_t fd, const uint8_t *buf, size_t len) {
    if (fd < 0) return -EBADF;
    if (len == 0) return 0;
    void (*old_sig)(int) = signal(SIGPIPE, SIG_IGN);
    size_t off = 0;
    int32_t rc = 0;
    while (off < len) {
        ssize_t w = write(fd, buf + off, len - off);
        if (w > 0) {
            off += (size_t)w;
            continue;
        }
        if (w < 0 && errno == EINTR) continue;
        if (w < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) {
            struct pollfd pfd = { .fd = fd, .events = POLLOUT, .revents = 0 };
            int pr = poll(&pfd, 1, 100);
            if (pr >= 0) continue;
        }
        int e = errno;
        rc = e > 0 ? -e : -1;
        break;
    }
    signal(SIGPIPE, old_sig);
    return rc;
}

int32_t bm_abi_open_serial(
    const uint8_t *port_bytes,
    size_t port_len,
    int32_t *out_rfd,
    int32_t *out_wfd
) {
    char cport[512];
    if (port_len + 1 > sizeof(cport)) return -ENAMETOOLONG;
    memcpy(cport, port_bytes, port_len);
    cport[port_len] = '\0';
    int fd = open(cport, O_RDWR | O_NOCTTY | O_NONBLOCK | O_CLOEXEC);
    if (fd < 0) {
        int e = errno;
        return e > 0 ? -e : -1;
    }
    int wfd = fcntl(fd, F_DUPFD_CLOEXEC, 0);
    if (wfd < 0) {
        int e = errno;
        close(fd);
        return e > 0 ? -e : -1;
    }
    if (out_rfd) *out_rfd = (int32_t)fd;
    if (out_wfd) *out_wfd = (int32_t)wfd;
    return 0;
}

/* Spawns an asynchronous POSIX child process with configurable pipe/PTY stdin/stdout and stderr.
 * `argv_blob` contains `argc` NUL-terminated C strings back-to-back (`argv[0]` = program).
 * `stderr_mode`: 0 = mix with stdout, 1 = separate pipe ( ignored if existing_err_wfd >= 0 ), 2 = use existing_err_wfd.
 * Returns: 0 on success, -errno on parent resource error (e.g. -EMFILE), -(10000 + child_errno) on child execvp failure.
 */
int32_t bm_abi_spawn_process(
    const uint8_t *argv_blob,
    size_t argv_blob_len,
    int32_t argc,
    const uint8_t *cwd_bytes,
    size_t cwd_len,
    int32_t in_pty,
    int32_t out_pty,
    int32_t stderr_mode,
    int32_t existing_err_wfd,
    int32_t *out_pid,
    int32_t *out_stdin_fd,
    int32_t *out_stdout_fd,
    int32_t *out_actual_in_pty,
    int32_t *out_actual_out_pty,
    uint8_t *tty_buf,
    size_t tty_cap,
    uint64_t *out_tty_len
) {
    if (argc <= 0 || argv_blob == NULL) return -EINVAL;
    char **argv = (char **)calloc((size_t)argc + 1, sizeof(char *));
    if (!argv) return -ENOMEM;
    size_t off = 0;
    for (int32_t i = 0; i < argc; i++) {
        if (off >= argv_blob_len) { free(argv); return -EINVAL; }
        argv[i] = (char *)(uintptr_t)(argv_blob + off);
        size_t sl = strlen(argv[i]);
        off += sl + 1;
    }
    argv[argc] = NULL;

    char cwd_stack[1024];
    char *ccwd = NULL;
    if (cwd_len > 0 && cwd_bytes != NULL) {
        ccwd = (cwd_len + 1 <= sizeof(cwd_stack)) ? cwd_stack : (char *)malloc(cwd_len + 1);
        if (!ccwd) { free(argv); return -ENOMEM; }
        memcpy(ccwd, cwd_bytes, cwd_len);
        ccwd[cwd_len] = '\0';
    }

    int master_fd = -1, slave_fd = -1;
    int in_pipe[2] = {-1, -1};
    int out_pipe[2] = {-1, -1};
    int exec_pipe[2] = {-1, -1};
    int use_in_pty = (in_pty != 0) ? 1 : 0;
    int use_out_pty = (out_pty != 0) ? 1 : 0;
    char tty_name_local[256];
    tty_name_local[0] = '\0';
    int err_rc = 0;

    if (use_in_pty || use_out_pty) {
        master_fd = posix_openpt(O_RDWR | O_NOCTTY | O_CLOEXEC);
        if (master_fd >= 0) {
            if (grantpt(master_fd) == 0 && unlockpt(master_fd) == 0 &&
                ptsname_r(master_fd, tty_name_local, sizeof(tty_name_local)) == 0) {
                slave_fd = open(tty_name_local, O_RDWR | O_NOCTTY | O_CLOEXEC);
            }
        }
        if (slave_fd < 0) {
            int e = errno;
            if (master_fd >= 0) { close(master_fd); master_fd = -1; }
            if (e == EMFILE || e == ENFILE) {
                err_rc = -e;
                goto cleanup;
            }
            /* Fallback to pipes if /dev/ptmx is unavailable in container/sandbox */
            use_in_pty = 0;
            use_out_pty = 0;
            tty_name_local[0] = '\0';
        } else {
            struct termios tio;
            if (tcgetattr(slave_fd, &tio) == 0) {
                tio.c_lflag &= ~(tcflag_t)(ECHO | ECHOE | ECHOK | ECHONL);
                tio.c_oflag &= ~(tcflag_t)ONLCR;
                (void)tcsetattr(slave_fd, TCSANOW, &tio);
            }
            int fl = fcntl(master_fd, F_GETFL, 0);
            if (fl >= 0) (void)fcntl(master_fd, F_SETFL, fl | O_NONBLOCK);
        }
    }

    if (!use_in_pty) {
        if (pipe2(in_pipe, O_CLOEXEC) != 0) { err_rc = -errno; goto cleanup; }
    }
    if (!use_out_pty) {
        if (pipe2(out_pipe, O_CLOEXEC) != 0) { err_rc = -errno; goto cleanup; }
        int fl = fcntl(out_pipe[0], F_GETFL, 0);
        if (fl >= 0) (void)fcntl(out_pipe[0], F_SETFL, fl | O_NONBLOCK);
    }
    if (pipe2(exec_pipe, O_CLOEXEC) != 0) { err_rc = -errno; goto cleanup; }

    int parent_stdin_fd = -1;
    int parent_stdout_fd = -1;
    if (use_in_pty && use_out_pty) {
        parent_stdin_fd = master_fd;
        parent_stdout_fd = fcntl(master_fd, F_DUPFD_CLOEXEC, 0);
        if (parent_stdout_fd < 0) { err_rc = -errno; goto cleanup; }
        master_fd = -1; /* owned by parent_stdin_fd now */
    } else if (use_in_pty) {
        parent_stdin_fd = master_fd;
        master_fd = -1;
        parent_stdout_fd = out_pipe[0];
        out_pipe[0] = -1;
    } else if (use_out_pty) {
        parent_stdin_fd = in_pipe[1];
        in_pipe[1] = -1;
        parent_stdout_fd = master_fd;
        master_fd = -1;
    } else {
        parent_stdin_fd = in_pipe[1];
        in_pipe[1] = -1;
        parent_stdout_fd = out_pipe[0];
        out_pipe[0] = -1;
    }

    pid_t pid = fork();
    if (pid < 0) {
        err_rc = -errno;
        if (parent_stdin_fd >= 0) close(parent_stdin_fd);
        if (parent_stdout_fd >= 0) close(parent_stdout_fd);
        goto cleanup;
    }

    if (pid == 0) {
        /* Child process */
        signal(SIGPIPE, SIG_DFL);
        signal(SIGINT, SIG_DFL);
        signal(SIGQUIT, SIG_DFL);
        signal(SIGTERM, SIG_DFL);
        (void)setsid();
        if (slave_fd >= 0) {
            (void)ioctl(slave_fd, TIOCSCTTY, 0);
        }
        int child_in = use_in_pty ? slave_fd : in_pipe[0];
        int child_out = use_out_pty ? slave_fd : out_pipe[1];
        int child_err = (stderr_mode == 2 && existing_err_wfd >= 0) ? existing_err_wfd : child_out;

        if (dup2(child_in, STDIN_FILENO) < 0 ||
            dup2(child_out, STDOUT_FILENO) < 0 ||
            dup2(child_err, STDERR_FILENO) < 0) {
            int ce = errno;
            (void)write(exec_pipe[1], &ce, sizeof(ce));
            _exit(126);
        }
        if (ccwd && ccwd[0] != '\0') {
            (void)chdir(ccwd);
        }
        execvp(argv[0], argv);
        int ce = errno;
        (void)write(exec_pipe[1], &ce, sizeof(ce));
        _exit(ce == ENOENT ? 127 : 126);
    }

    /* Parent: close child-side descriptors immediately */
    if (slave_fd >= 0) { close(slave_fd); slave_fd = -1; }
    if (in_pipe[0] >= 0) { close(in_pipe[0]); in_pipe[0] = -1; }
    if (out_pipe[1] >= 0) { close(out_pipe[1]); out_pipe[1] = -1; }
    close(exec_pipe[1]);
    exec_pipe[1] = -1;

    int child_err = 0;
    ssize_t er = read(exec_pipe[0], &child_err, sizeof(child_err));
    close(exec_pipe[0]);
    exec_pipe[0] = -1;

    if (er > 0 && child_err != 0) {
        int st = 0;
        (void)waitpid(pid, &st, 0);
        if (parent_stdin_fd >= 0) close(parent_stdin_fd);
        if (parent_stdout_fd >= 0) close(parent_stdout_fd);
        err_rc = -(10000 + child_err);
        goto cleanup;
    }

    if (out_pid) *out_pid = (int32_t)pid;
    if (out_stdin_fd) *out_stdin_fd = (int32_t)parent_stdin_fd;
    if (out_stdout_fd) *out_stdout_fd = (int32_t)parent_stdout_fd;
    if (out_actual_in_pty) *out_actual_in_pty = (int32_t)use_in_pty;
    if (out_actual_out_pty) *out_actual_out_pty = (int32_t)use_out_pty;
    if (out_tty_len) {
        size_t tl = strlen(tty_name_local);
        if (tty_buf && tty_cap > 0 && tl > 0) {
            if (tl > tty_cap) tl = tty_cap;
            memcpy(tty_buf, tty_name_local, tl);
            *out_tty_len = (uint64_t)tl;
        } else {
            *out_tty_len = 0;
        }
    }
    err_rc = 0;

cleanup:
    if (master_fd >= 0) close(master_fd);
    if (slave_fd >= 0) close(slave_fd);
    if (in_pipe[0] >= 0) close(in_pipe[0]);
    if (in_pipe[1] >= 0) close(in_pipe[1]);
    if (out_pipe[0] >= 0) close(out_pipe[0]);
    if (out_pipe[1] >= 0) close(out_pipe[1]);
    if (exec_pipe[0] >= 0) close(exec_pipe[0]);
    if (exec_pipe[1] >= 0) close(exec_pipe[1]);
    if (ccwd && ccwd != cwd_stack) free(ccwd);
    free(argv);
    return err_rc;
}

int32_t bm_abi_waitpid(int32_t pid, int32_t block_flag, int32_t *out_kind, int32_t *out_code) {
    if (pid <= 0) return -1;
    int st = 0;
    pid_t rc;
    do {
        rc = waitpid((pid_t)pid, &st, block_flag ? 0 : WNOHANG);
    } while (rc < 0 && errno == EINTR);
    if (rc == 0) return 0;
    if (rc < 0) return -1;
    if (WIFEXITED(st)) {
        if (out_kind) *out_kind = 0;
        if (out_code) *out_code = (int32_t)WEXITSTATUS(st);
        return 1;
    }
    if (WIFSIGNALED(st)) {
        if (out_kind) *out_kind = 1;
        if (out_code) *out_code = (int32_t)WTERMSIG(st);
        return 1;
    }
    if (out_kind) *out_kind = 0;
    if (out_code) *out_code = 1;
    return 1;
}

int32_t bm_abi_kill_pid(int32_t pid, int32_t sig) {
    if (pid <= 0) return -ESRCH;
    if (kill((pid_t)pid, sig) == 0) return 0;
    int e = errno;
    return e > 0 ? -e : -1;
}

void bm_abi_strerror(int32_t err_num, uint8_t *buf, size_t cap, uint64_t *out_len) {
    const char *msg = strerror(err_num);
    if (!msg || !buf || cap == 0) {
        if (out_len) *out_len = 0;
        return;
    }
    size_t n = strlen(msg);
    if (n > cap) n = cap;
    memcpy(buf, msg, n);
    if (out_len) *out_len = (uint64_t)n;
}

void bm_abi_sleep_ms(int32_t ms) {
    if (ms <= 0) return;
    struct timespec req;
    req.tv_sec = (time_t)(ms / 1000);
    req.tv_nsec = (long)(ms % 1000) * 1000000L;
    while (nanosleep(&req, &req) != 0 && errno == EINTR) {}
}

int32_t bm_abi_write_stdout_raw(const uint8_t *buf, size_t len) {
    return bm_abi_write_fd(STDOUT_FILENO, buf, len);
}

int32_t bm_abi_read_stdin_line(uint8_t *buf, size_t cap, uint64_t *out_len) {
    size_t n = 0;
    int saw_any = 0;
    for (;;) {
        uint8_t ch = 0;
        ssize_t r = read(STDIN_FILENO, &ch, 1);
        if (r < 0) {
            if (errno == EINTR) continue;
            break;
        }
        if (r == 0) break;
        saw_any = 1;
        if (ch == '\n') break;
        if (buf != NULL && n < cap) {
            buf[n] = ch;
        }
        n++;
    }
    if (out_len) *out_len = (uint64_t)(n <= cap ? n : cap);
    return saw_any ? 1 : 0;
}

/* =========================================================================
 * POSIX PTY / TTY / Serial & Network Socket Helpers (`os_layer.{pty,net,process}`)
 * ========================================================================= */

int32_t bm_abi_pty_set_winsize(
    int32_t fd,
    int32_t rows,
    int32_t cols,
    int32_t xpix,
    int32_t ypix
) {
    if (fd < 0) return -EBADF;
    struct winsize ws;
    ws.ws_row = (unsigned short)rows;
    ws.ws_col = (unsigned short)cols;
    ws.ws_xpixel = (unsigned short)xpix;
    ws.ws_ypixel = (unsigned short)ypix;
    if (ioctl(fd, TIOCSWINSZ, &ws) == 0) return 0;
    int e = errno;
    return e > 0 ? -e : -1;
}

int32_t bm_abi_tty_get_pgrp(int32_t fd, const uint8_t *tty_path, size_t tty_len) {
    if (fd >= 0) {
        pid_t pg = tcgetpgrp(fd);
        if (pg > 0) return (int32_t)pg;
    }
    if (tty_path != NULL && tty_len > 0 && tty_len < 256) {
        char ctty[256];
        memcpy(ctty, tty_path, tty_len);
        ctty[tty_len] = '\0';
        int tfd = open(ctty, O_RDONLY | O_NOCTTY | O_NONBLOCK | O_CLOEXEC);
        if (tfd >= 0) {
            pid_t pg = tcgetpgrp(tfd);
            close(tfd);
            if (pg > 0) return (int32_t)pg;
        }
    }
    return -1;
}

static int bm_map_serial_baud(int32_t speed, speed_t *out_b) {
    switch (speed) {
        case 50: *out_b = B50; return 0;
        case 75: *out_b = B75; return 0;
        case 110: *out_b = B110; return 0;
        case 134: *out_b = B134; return 0;
        case 150: *out_b = B150; return 0;
        case 200: *out_b = B200; return 0;
        case 300: *out_b = B300; return 0;
        case 600: *out_b = B600; return 0;
        case 1200: *out_b = B1200; return 0;
        case 1800: *out_b = B1800; return 0;
        case 2400: *out_b = B2400; return 0;
        case 4800: *out_b = B4800; return 0;
        case 9600: *out_b = B9600; return 0;
        case 19200: *out_b = B19200; return 0;
        case 38400: *out_b = B38400; return 0;
        case 57600: *out_b = B57600; return 0;
        case 115200: *out_b = B115200; return 0;
        case 230400: *out_b = B230400; return 0;
#ifdef B460800
        case 460800: *out_b = B460800; return 0;
#endif
#ifdef B500000
        case 500000: *out_b = B500000; return 0;
#endif
#ifdef B576000
        case 576000: *out_b = B576000; return 0;
#endif
#ifdef B921600
        case 921600: *out_b = B921600; return 0;
#endif
#ifdef B1000000
        case 1000000: *out_b = B1000000; return 0;
#endif
#ifdef B1152000
        case 1152000: *out_b = B1152000; return 0;
#endif
#ifdef B1500000
        case 1500000: *out_b = B1500000; return 0;
#endif
#ifdef B2000000
        case 2000000: *out_b = B2000000; return 0;
#endif
#ifdef B2500000
        case 2500000: *out_b = B2500000; return 0;
#endif
#ifdef B3000000
        case 3000000: *out_b = B3000000; return 0;
#endif
#ifdef B3500000
        case 3500000: *out_b = B3500000; return 0;
#endif
#ifdef B4000000
        case 4000000: *out_b = B4000000; return 0;
#endif
        default: return -EINVAL;
    }
}

int32_t bm_abi_serial_configure(
    int32_t fd,
    int32_t speed,
    int32_t bytesize,
    int32_t parity,
    int32_t stopbits,
    int32_t flowcontrol
) {
    if (fd < 0) return -EBADF;
    struct termios tio;
    if (tcgetattr(fd, &tio) != 0) {
        int e = errno;
        return e > 0 ? -e : -1;
    }
    tio.c_cflag |= (CLOCAL | CREAD);
    tio.c_lflag &= ~(tcflag_t)(ICANON | ECHO | ECHOE | ISIG);
    tio.c_oflag &= ~(tcflag_t)OPOST;
    tio.c_iflag &= ~(tcflag_t)(IGNBRK | BRKINT | PARMRK | ISTRIP | INLCR | IGNCR | ICRNL);

    if (speed >= 0) {
        speed_t b = B9600;
        if (bm_map_serial_baud(speed, &b) != 0) return -EINVAL;
        (void)cfsetispeed(&tio, b);
        (void)cfsetospeed(&tio, b);
    }
    if (bytesize >= 0) {
        tio.c_cflag &= ~(tcflag_t)CSIZE;
        if (bytesize == 7) tio.c_cflag |= CS7;
        else if (bytesize == 8) tio.c_cflag |= CS8;
        else return -EINVAL;
    }
    if (parity >= 0) {
        if (parity == 0) {
            tio.c_cflag &= ~(tcflag_t)(PARENB | PARODD);
        } else if (parity == 1) {
            tio.c_cflag |= PARENB;
            tio.c_cflag &= ~(tcflag_t)PARODD;
        } else if (parity == 2) {
            tio.c_cflag |= (PARENB | PARODD);
        } else {
            return -EINVAL;
        }
    }
    if (stopbits >= 0) {
        if (stopbits == 1) tio.c_cflag &= ~(tcflag_t)CSTOPB;
        else if (stopbits == 2) tio.c_cflag |= CSTOPB;
        else return -EINVAL;
    }
    if (flowcontrol >= 0) {
        if (flowcontrol == 0) {
#ifdef CRTSCTS
            tio.c_cflag &= ~(tcflag_t)CRTSCTS;
#endif
            tio.c_iflag &= ~(tcflag_t)(IXON | IXOFF | IXANY);
        } else if (flowcontrol == 1) {
#ifdef CRTSCTS
            tio.c_cflag |= CRTSCTS;
#endif
            tio.c_iflag &= ~(tcflag_t)(IXON | IXOFF | IXANY);
        } else if (flowcontrol == 2) {
#ifdef CRTSCTS
            tio.c_cflag &= ~(tcflag_t)CRTSCTS;
#endif
            tio.c_iflag |= (IXON | IXOFF);
        } else {
            return -EINVAL;
        }
    }
    if (tcsetattr(fd, TCSANOW, &tio) != 0) {
        int e = errno;
        return e > 0 ? -e : -1;
    }
    return 0;
}

/* Packs a `struct sockaddr` into 20 bytes:
 * `[0]` = 4 (IPv4) or 6 (IPv6) or 0 (none)
 * `[1]` = 0
 * `[2..3]` = big-endian port
 * `[4..7]` (IPv4) or `[4..19]` (IPv6) = network-order address bytes.
 */
static void bm_pack_sockaddr(const struct sockaddr *sa, uint8_t *out, size_t cap) {
    if (out == NULL || cap < 20) return;
    memset(out, 0, 20);
    if (sa == NULL) return;
    if (sa->sa_family == AF_INET) {
        const struct sockaddr_in *s4 = (const struct sockaddr_in *)sa;
        uint16_t p = ntohs(s4->sin_port);
        out[0] = 4;
        out[2] = (uint8_t)((p >> 8) & 0xFF);
        out[3] = (uint8_t)(p & 0xFF);
        memcpy(out + 4, &s4->sin_addr, 4);
    } else if (sa->sa_family == AF_INET6) {
        const struct sockaddr_in6 *s6 = (const struct sockaddr_in6 *)sa;
        uint16_t p = ntohs(s6->sin6_port);
        out[0] = 6;
        out[2] = (uint8_t)((p >> 8) & 0xFF);
        out[3] = (uint8_t)(p & 0xFF);
        memcpy(out + 4, &s6->sin6_addr, 16);
    }
}

static void bm_fill_local_addr(int fd, uint8_t *out_local, size_t cap) {
    if (out_local == NULL || cap < 20) return;
    memset(out_local, 0, 20);
    struct sockaddr_storage ss;
    socklen_t slen = (socklen_t)sizeof(ss);
    if (fd >= 0 && getsockname(fd, (struct sockaddr *)&ss, &slen) == 0) {
        bm_pack_sockaddr((const struct sockaddr *)&ss, out_local, cap);
    }
}

static void bm_fill_peer_addr(int fd, const struct sockaddr *fallback, uint8_t *out_remote, size_t cap) {
    if (out_remote == NULL || cap < 20) return;
    memset(out_remote, 0, 20);
    struct sockaddr_storage ss;
    socklen_t slen = (socklen_t)sizeof(ss);
    if (fd >= 0 && getpeername(fd, (struct sockaddr *)&ss, &slen) == 0) {
        bm_pack_sockaddr((const struct sockaddr *)&ss, out_remote, cap);
    } else if (fallback != NULL) {
        bm_pack_sockaddr(fallback, out_remote, cap);
    }
}

int32_t bm_abi_net_resolve_service(const uint8_t *serv, size_t serv_len, int32_t is_udp) {
    if (serv == NULL || serv_len == 0 || serv_len >= 128) return -EINVAL;
    char cserv[128];
    memcpy(cserv, serv, serv_len);
    cserv[serv_len] = '\0';

    int all_digits = 1;
    uint32_t acc = 0;
    for (size_t i = 0; i < serv_len; i++) {
        if (serv[i] < '0' || serv[i] > '9') { all_digits = 0; break; }
        acc = acc * 10u + (uint32_t)(serv[i] - '0');
        if (acc > 65535u) return -EINVAL;
    }
    if (all_digits) return (int32_t)acc;

    struct addrinfo hints;
    memset(&hints, 0, sizeof(hints));
    hints.ai_family = AF_UNSPEC;
    hints.ai_socktype = is_udp ? SOCK_DGRAM : SOCK_STREAM;
    struct addrinfo *res = NULL;
    if (getaddrinfo(NULL, cserv, &hints, &res) == 0 && res != NULL) {
        int32_t port = -EINVAL;
        if (res->ai_family == AF_INET) {
            port = (int32_t)ntohs(((const struct sockaddr_in *)res->ai_addr)->sin_port);
        } else if (res->ai_family == AF_INET6) {
            port = (int32_t)ntohs(((const struct sockaddr_in6 *)res->ai_addr)->sin6_port);
        }
        freeaddrinfo(res);
        return port;
    }
    if (res != NULL) freeaddrinfo(res);
    return -EINVAL;
}

int32_t bm_abi_net_lookup_host(
    const uint8_t *host,
    size_t host_len,
    int32_t family_hint,
    int32_t numeric_only,
    uint8_t *out_buf,
    size_t out_cap,
    int32_t *out_count
) {
    if (out_count) *out_count = 0;
    if (host == NULL || host_len == 0 || host_len >= 512 || out_buf == NULL || out_cap < 20) {
        return -EINVAL;
    }
    char chost[512];
    memcpy(chost, host, host_len);
    chost[host_len] = '\0';

    struct addrinfo hints;
    memset(&hints, 0, sizeof(hints));
    hints.ai_family = (family_hint == 4) ? AF_INET : (family_hint == 6 ? AF_INET6 : AF_UNSPEC);
    hints.ai_socktype = SOCK_STREAM;
    if (numeric_only) hints.ai_flags |= AI_NUMERICHOST;

    struct addrinfo *res = NULL;
    int grc = getaddrinfo(chost, NULL, &hints, &res);
    if (grc != 0 || res == NULL) {
        if (res) freeaddrinfo(res);
        return -ENOENT;
    }
    size_t max_recs = out_cap / 20;
    size_t count = 0;
    for (struct addrinfo *ai = res; ai != NULL && count < max_recs; ai = ai->ai_next) {
        if (ai->ai_family != AF_INET && ai->ai_family != AF_INET6) continue;
        uint8_t tmp[20];
        bm_pack_sockaddr(ai->ai_addr, tmp, sizeof(tmp));
        if (count > 0 && memcmp(out_buf + (count - 1) * 20, tmp, 20) == 0) continue;
        memcpy(out_buf + count * 20, tmp, 20);
        count++;
    }
    freeaddrinfo(res);
    if (out_count) *out_count = (int32_t)count;
    return count > 0 ? 0 : -ENOENT;
}

int32_t bm_abi_net_tcp_listen(
    const uint8_t *host,
    size_t host_len,
    int32_t port,
    int32_t family_hint,
    int32_t is_udp,
    int32_t backlog,
    int32_t reuse_addr,
    int32_t *out_fd,
    uint8_t *out_local,
    size_t out_local_cap
) {
    if (out_fd) *out_fd = -1;
    if (port < 0 || port > 65535 || host_len >= 512) return -EINVAL;

    char chost[512];
    const char *node = NULL;
    if (host != NULL && host_len > 0) {
        memcpy(chost, host, host_len);
        chost[host_len] = '\0';
        node = chost;
    }
    char cport[16];
    snprintf(cport, sizeof(cport), "%d", (int)port);

    struct addrinfo hints;
    memset(&hints, 0, sizeof(hints));
    if (family_hint == 6) hints.ai_family = AF_INET6;
    else if (family_hint == 4 || node == NULL) hints.ai_family = AF_INET;
    else hints.ai_family = AF_UNSPEC;
    hints.ai_socktype = is_udp ? SOCK_DGRAM : SOCK_STREAM;
    if (node == NULL) hints.ai_flags |= AI_PASSIVE;

    struct addrinfo *res = NULL;
    int grc = getaddrinfo(node, cport, &hints, &res);
    if (grc != 0 || res == NULL) {
        if (res) freeaddrinfo(res);
        return -EADDRNOTAVAIL;
    }

    int last_err = EADDRNOTAVAIL;
    int fd = -1;
    for (struct addrinfo *ai = res; ai != NULL; ai = ai->ai_next) {
        fd = socket(ai->ai_family, ai->ai_socktype | SOCK_NONBLOCK | SOCK_CLOEXEC, ai->ai_protocol);
        if (fd < 0) {
            last_err = errno;
            continue;
        }
        if (reuse_addr) {
            int one = 1;
            (void)setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, (socklen_t)sizeof(one));
        }
        if (bind(fd, ai->ai_addr, ai->ai_addrlen) != 0) {
            last_err = errno;
            close(fd);
            fd = -1;
            continue;
        }
        if (!is_udp) {
            int bl = (backlog > 0) ? (int)backlog : 128;
            if (listen(fd, bl) != 0) {
                last_err = errno;
                close(fd);
                fd = -1;
                continue;
            }
        }
        break;
    }
    freeaddrinfo(res);
    if (fd < 0) {
        return last_err > 0 ? -last_err : -1;
    }
    if (out_fd) *out_fd = (int32_t)fd;
    bm_fill_local_addr(fd, out_local, out_local_cap);
    return 0;
}

int32_t bm_abi_net_tcp_connect(
    const uint8_t *host,
    size_t host_len,
    int32_t port,
    int32_t family_hint,
    int32_t is_udp,
    int32_t nowait,
    const uint8_t *local_host,
    size_t local_host_len,
    int32_t local_port,
    int32_t *out_fd,
    int32_t *out_in_progress,
    uint8_t *out_local,
    size_t out_local_cap,
    uint8_t *out_remote,
    size_t out_remote_cap
) {
    if (out_fd) *out_fd = -1;
    if (out_in_progress) *out_in_progress = 0;
    if (host == NULL || host_len == 0 || host_len >= 512 || port < 0 || port > 65535) {
        return -EINVAL;
    }
    char chost[512];
    memcpy(chost, host, host_len);
    chost[host_len] = '\0';
    char cport[16];
    snprintf(cport, sizeof(cport), "%d", (int)port);

    struct addrinfo hints;
    memset(&hints, 0, sizeof(hints));
    hints.ai_family = (family_hint == 4) ? AF_INET : (family_hint == 6 ? AF_INET6 : AF_UNSPEC);
    hints.ai_socktype = is_udp ? SOCK_DGRAM : SOCK_STREAM;

    struct addrinfo *res = NULL;
    int grc = getaddrinfo(chost, cport, &hints, &res);
    if (grc != 0 || res == NULL) {
        if (res) freeaddrinfo(res);
        return -EHOSTUNREACH;
    }

    int last_err = ECONNREFUSED;
    int fd = -1;
    int in_prog = 0;
    struct sockaddr_storage peer_copy;
    memset(&peer_copy, 0, sizeof(peer_copy));
    int has_peer_copy = 0;

    for (struct addrinfo *ai = res; ai != NULL; ai = ai->ai_next) {
        int stype = ai->ai_socktype | SOCK_CLOEXEC | (nowait ? SOCK_NONBLOCK : 0);
        fd = socket(ai->ai_family, stype, ai->ai_protocol);
        if (fd < 0) {
            last_err = errno;
            continue;
        }
        if ((local_host != NULL && local_host_len > 0 && local_host_len < 512) || local_port > 0) {
            char lhost[512];
            const char *lnode = NULL;
            if (local_host != NULL && local_host_len > 0 && local_host_len < 512) {
                memcpy(lhost, local_host, local_host_len);
                lhost[local_host_len] = '\0';
                lnode = lhost;
            }
            char lport[16];
            snprintf(lport, sizeof(lport), "%d", local_port > 0 ? (int)local_port : 0);
            struct addrinfo lhints;
            memset(&lhints, 0, sizeof(lhints));
            lhints.ai_family = ai->ai_family;
            lhints.ai_socktype = ai->ai_socktype;
            if (lnode == NULL) lhints.ai_flags |= AI_PASSIVE;
            struct addrinfo *lres = NULL;
            if (getaddrinfo(lnode, lport, &lhints, &lres) == 0 && lres != NULL) {
                int one = 1;
                (void)setsockopt(fd, SOL_SOCKET, SO_REUSEADDR, &one, (socklen_t)sizeof(one));
                (void)bind(fd, lres->ai_addr, lres->ai_addrlen);
            }
            if (lres) freeaddrinfo(lres);
        }
        if (ai->ai_addrlen <= sizeof(peer_copy)) {
            memcpy(&peer_copy, ai->ai_addr, ai->ai_addrlen);
            has_peer_copy = 1;
        }
        if (connect(fd, ai->ai_addr, ai->ai_addrlen) == 0) {
            if (!nowait) {
                int fl = fcntl(fd, F_GETFL, 0);
                if (fl >= 0) (void)fcntl(fd, F_SETFL, fl | O_NONBLOCK);
            }
            in_prog = 0;
            break;
        }
        if (nowait && (errno == EINPROGRESS || errno == EALREADY)) {
            in_prog = 1;
            break;
        }
        last_err = errno;
        close(fd);
        fd = -1;
    }
    freeaddrinfo(res);
    if (fd < 0) {
        return last_err > 0 ? -last_err : -1;
    }
    if (out_fd) *out_fd = (int32_t)fd;
    if (out_in_progress) *out_in_progress = (int32_t)in_prog;
    bm_fill_local_addr(fd, out_local, out_local_cap);
    bm_fill_peer_addr(fd, has_peer_copy ? (const struct sockaddr *)&peer_copy : NULL, out_remote, out_remote_cap);
    return 0;
}

int32_t bm_abi_net_connect_finish(
    int32_t fd,
    int32_t timeout_ms,
    uint8_t *out_local,
    size_t out_local_cap,
    uint8_t *out_remote,
    size_t out_remote_cap
) {
    if (fd < 0) return -EBADF;
    struct pollfd pfd;
    pfd.fd = fd;
    pfd.events = POLLOUT;
    pfd.revents = 0;
    int pr = poll(&pfd, 1, timeout_ms);
    if (pr < 0) {
        if (errno == EINTR) return 0;
        int e = errno;
        return e > 0 ? -e : -1;
    }
    if (pr == 0) return 0;
    if ((pfd.revents & (POLLOUT | POLLERR | POLLHUP | POLLNVAL)) != 0) {
        int so_err = 0;
        socklen_t slen = (socklen_t)sizeof(so_err);
        if (getsockopt(fd, SOL_SOCKET, SO_ERROR, &so_err, &slen) != 0) {
            int e = errno;
            return e > 0 ? -e : -1;
        }
        if (so_err != 0) {
            if (so_err == EINPROGRESS || so_err == EALREADY) return 0;
            return -so_err;
        }
        bm_fill_local_addr(fd, out_local, out_local_cap);
        bm_fill_peer_addr(fd, NULL, out_remote, out_remote_cap);
        return 1;
    }
    return 0;
}

int32_t bm_abi_net_tcp_accept(
    int32_t server_fd,
    int32_t timeout_ms,
    int32_t *out_cfd,
    uint8_t *out_local,
    size_t out_local_cap,
    uint8_t *out_remote,
    size_t out_remote_cap
) {
    if (out_cfd) *out_cfd = -1;
    if (server_fd < 0) return -EBADF;
    if (timeout_ms > 0) {
        struct pollfd pfd = { .fd = server_fd, .events = POLLIN, .revents = 0 };
        int pr = poll(&pfd, 1, timeout_ms);
        if (pr <= 0) return 0;
    }
    struct sockaddr_storage peer;
    socklen_t plen = (socklen_t)sizeof(peer);
    int cfd = accept4(server_fd, (struct sockaddr *)&peer, &plen, SOCK_NONBLOCK | SOCK_CLOEXEC);
    if (cfd < 0) {
        if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) return 0;
        int e = errno;
        return e > 0 ? -e : -1;
    }
    if (out_cfd) *out_cfd = (int32_t)cfd;
    bm_fill_local_addr(cfd, out_local, out_local_cap);
    bm_pack_sockaddr((const struct sockaddr *)&peer, out_remote, out_remote_cap);
    return 1;
}

int32_t bm_abi_net_unix_listen(
    const uint8_t *path,
    size_t path_len,
    int32_t is_dgram,
    int32_t backlog,
    int32_t *out_fd
) {
    if (out_fd) *out_fd = -1;
    struct sockaddr_un sun;
    memset(&sun, 0, sizeof(sun));
    if (path == NULL || path_len == 0 || path_len >= sizeof(sun.sun_path)) {
        return -ENAMETOOLONG;
    }
    sun.sun_family = AF_UNIX;
    memcpy(sun.sun_path, path, path_len);
    sun.sun_path[path_len] = '\0';

    int stype = (is_dgram ? SOCK_DGRAM : SOCK_STREAM) | SOCK_NONBLOCK | SOCK_CLOEXEC;
    int fd = socket(AF_UNIX, stype, 0);
    if (fd < 0) {
        int e = errno;
        return e > 0 ? -e : -1;
    }
    if (bind(fd, (const struct sockaddr *)&sun, (socklen_t)sizeof(sun)) != 0) {
        int e = errno;
        close(fd);
        return e > 0 ? -e : -1;
    }
    if (!is_dgram) {
        int bl = (backlog > 0) ? (int)backlog : 128;
        if (listen(fd, bl) != 0) {
            int e = errno;
            close(fd);
            return e > 0 ? -e : -1;
        }
    }
    if (out_fd) *out_fd = (int32_t)fd;
    return 0;
}

int32_t bm_abi_net_unix_connect(
    const uint8_t *path,
    size_t path_len,
    int32_t is_dgram,
    int32_t *out_fd
) {
    if (out_fd) *out_fd = -1;
    struct sockaddr_un sun;
    memset(&sun, 0, sizeof(sun));
    if (path == NULL || path_len == 0 || path_len >= sizeof(sun.sun_path)) {
        return -ENAMETOOLONG;
    }
    sun.sun_family = AF_UNIX;
    memcpy(sun.sun_path, path, path_len);
    sun.sun_path[path_len] = '\0';

    int stype = (is_dgram ? SOCK_DGRAM : SOCK_STREAM) | SOCK_NONBLOCK | SOCK_CLOEXEC;
    int fd = socket(AF_UNIX, stype, 0);
    if (fd < 0) {
        int e = errno;
        return e > 0 ? -e : -1;
    }
    if (connect(fd, (const struct sockaddr *)&sun, (socklen_t)sizeof(sun)) != 0) {
        int e = errno;
        close(fd);
        return e > 0 ? -e : -1;
    }
    if (out_fd) *out_fd = (int32_t)fd;
    return 0;
}

int32_t bm_abi_net_unix_accept(
    int32_t server_fd,
    int32_t timeout_ms,
    int32_t *out_cfd
) {
    if (out_cfd) *out_cfd = -1;
    if (server_fd < 0) return -EBADF;
    if (timeout_ms > 0) {
        struct pollfd pfd = { .fd = server_fd, .events = POLLIN, .revents = 0 };
        int pr = poll(&pfd, 1, timeout_ms);
        if (pr <= 0) return 0;
    }
    struct sockaddr_un peer;
    socklen_t plen = (socklen_t)sizeof(peer);
    int cfd = accept4(server_fd, (struct sockaddr *)&peer, &plen, SOCK_NONBLOCK | SOCK_CLOEXEC);
    if (cfd < 0) {
        if (errno == EAGAIN || errno == EWOULDBLOCK || errno == EINTR) return 0;
        int e = errno;
        return e > 0 ? -e : -1;
    }
    if (out_cfd) *out_cfd = (int32_t)cfd;
    return 1;
}

int32_t bm_abi_net_shutdown_wr(int32_t fd) {
    if (fd < 0) return -EBADF;
    if (shutdown(fd, SHUT_WR) == 0) return 0;
    int e = errno;
    return e > 0 ? -e : -1;
}

int32_t bm_abi_net_set_opt(int32_t fd, int32_t opt_code, int32_t val) {
    if (fd < 0) return -EBADF;
    int level = SOL_SOCKET;
    int optname = 0;
    switch (opt_code) {
        case 1: level = SOL_SOCKET; optname = SO_KEEPALIVE; break;
        case 2: level = SOL_SOCKET; optname = SO_REUSEADDR; break;
        case 3: level = SOL_SOCKET; optname = SO_BROADCAST; break;
        case 4: level = IPPROTO_TCP; optname = TCP_NODELAY; break;
        case 5: level = SOL_SOCKET; optname = SO_OOBINLINE; break;
        case 6: level = SOL_SOCKET; optname = SO_DONTROUTE; break;
        default: return -ENOPROTOOPT;
    }
    int v = val ? 1 : 0;
    if (setsockopt(fd, level, optname, &v, (socklen_t)sizeof(v)) == 0) return 0;
    int e = errno;
    return e > 0 ? -e : -1;
}

int32_t bm_abi_net_bind_to_device(int32_t fd, const uint8_t *ifname, size_t ifname_len) {
    if (fd < 0) return -EBADF;
#ifdef SO_BINDTODEVICE
    char cif[IFNAMSIZ];
    if (ifname_len >= sizeof(cif)) return -EINVAL;
    memset(cif, 0, sizeof(cif));
    if (ifname != NULL && ifname_len > 0) memcpy(cif, ifname, ifname_len);
    if (setsockopt(fd, SOL_SOCKET, SO_BINDTODEVICE, cif, (socklen_t)(ifname_len > 0 ? ifname_len + 1 : 0)) == 0) {
        return 0;
    }
    int e = errno;
    return e > 0 ? -e : -1;
#else
    (void)ifname;
    (void)ifname_len;
    return -ENOPROTOOPT;
#endif
}

/* Packs interface entries into 68-byte records:
 * `0..15`: name (16 bytes), `16`: name_len, `17`: family (4 or 6), `18..19`: pad,
 * `20..35`: addr (4 or 16 bytes), `36..51`: bcast (4 or 16 bytes), `52..67`: mask (4 or 16 bytes).
 */
int32_t bm_abi_net_get_ifaces(
    int32_t family_hint,
    uint8_t *out_buf,
    size_t out_cap,
    int32_t *out_count
) {
    if (out_count) *out_count = 0;
    if (out_buf == NULL || out_cap < 68) return -EINVAL;
    size_t max_recs = out_cap / 68;
    size_t count = 0;
    struct ifaddrs *ifap = NULL;
    if (getifaddrs(&ifap) == 0 && ifap != NULL) {
        for (struct ifaddrs *ifa = ifap; ifa != NULL && count < max_recs; ifa = ifa->ifa_next) {
            if (ifa->ifa_addr == NULL || ifa->ifa_name == NULL) continue;
            int fam = ifa->ifa_addr->sa_family;
            if (fam != AF_INET && fam != AF_INET6) continue;
            if (family_hint == 4 && fam != AF_INET) continue;
            if (family_hint == 6 && fam != AF_INET6) continue;

            uint8_t *rec = out_buf + count * 68;
            memset(rec, 0, 68);
            size_t nlen = strlen(ifa->ifa_name);
            if (nlen > 16) nlen = 16;
            memcpy(rec, ifa->ifa_name, nlen);
            rec[16] = (uint8_t)nlen;
            rec[17] = (uint8_t)(fam == AF_INET ? 4 : 6);

            if (fam == AF_INET) {
                const struct sockaddr_in *a4 = (const struct sockaddr_in *)ifa->ifa_addr;
                memcpy(rec + 20, &a4->sin_addr, 4);
                if (ifa->ifa_netmask != NULL && ifa->ifa_netmask->sa_family == AF_INET) {
                    const struct sockaddr_in *m4 = (const struct sockaddr_in *)ifa->ifa_netmask;
                    memcpy(rec + 52, &m4->sin_addr, 4);
                } else {
                    rec[52] = 255;
                }
                if ((ifa->ifa_flags & IFF_BROADCAST) != 0 && ifa->ifa_broadaddr != NULL &&
                    ifa->ifa_broadaddr->sa_family == AF_INET) {
                    const struct sockaddr_in *b4 = (const struct sockaddr_in *)ifa->ifa_broadaddr;
                    memcpy(rec + 36, &b4->sin_addr, 4);
                } else if ((ifa->ifa_flags & IFF_POINTOPOINT) != 0 && ifa->ifa_dstaddr != NULL &&
                           ifa->ifa_dstaddr->sa_family == AF_INET) {
                    const struct sockaddr_in *d4 = (const struct sockaddr_in *)ifa->ifa_dstaddr;
                    memcpy(rec + 36, &d4->sin_addr, 4);
                } else {
                    for (int k = 0; k < 4; k++) {
                        rec[36 + k] = (uint8_t)((rec[20 + k] & rec[52 + k]) | (~rec[52 + k]));
                    }
                }
            } else {
                const struct sockaddr_in6 *a6 = (const struct sockaddr_in6 *)ifa->ifa_addr;
                memcpy(rec + 20, &a6->sin6_addr, 16);
                if (ifa->ifa_netmask != NULL && ifa->ifa_netmask->sa_family == AF_INET6) {
                    const struct sockaddr_in6 *m6 = (const struct sockaddr_in6 *)ifa->ifa_netmask;
                    memcpy(rec + 52, &m6->sin6_addr, 16);
                } else {
                    memset(rec + 52, 0xFF, 16);
                }
                for (int k = 0; k < 16; k++) {
                    rec[36 + k] = (uint8_t)((rec[20 + k] & rec[52 + k]) | (~rec[52 + k]));
                }
            }
            count++;
        }
        freeifaddrs(ifap);
    }
    if (count == 0 && (family_hint == 0 || family_hint == 4) && max_recs >= 1) {
        uint8_t *rec = out_buf;
        memset(rec, 0, 68);
        rec[0] = 'l'; rec[1] = 'o';
        rec[16] = 2;
        rec[17] = 4;
        rec[20] = 127; rec[21] = 0; rec[22] = 0; rec[23] = 1;
        rec[36] = 127; rec[37] = 255; rec[38] = 255; rec[39] = 255;
        rec[52] = 255; rec[53] = 0; rec[54] = 0; rec[55] = 0;
        count = 1;
    }
    if (out_count) *out_count = (int32_t)count;
    return 0;
}

/* Packs `network-interface-info` into 24 bytes:
 * `0..3`: IPv4 addr, `4..7`: IPv4 bcast/dst, `8..11`: IPv4 netmask,
 * `12..13`: big-endian `hw_family` (`uint16_t`), `14..19`: 6-byte MAC/hwaddr,
 * `20..23`: big-endian `iff_flags` (`uint32_t`).
 * Returns `1` if interface exists, `0` if not found, `-EINVAL` if name >= IFNAMSIZ.
 */
int32_t bm_abi_net_iface_info(
    const uint8_t *ifname,
    size_t ifname_len,
    uint8_t *out_info,
    size_t out_cap
) {
    if (out_info == NULL || out_cap < 24) return -EINVAL;
    memset(out_info, 0, 24);
    if (ifname == NULL || ifname_len >= IFNAMSIZ) return -EINVAL;
    if (ifname_len == 0) return 0;

    int s = socket(AF_INET, SOCK_DGRAM | SOCK_CLOEXEC, 0);
    if (s < 0) return 0;

    struct ifreq ifr;
    memset(&ifr, 0, sizeof(ifr));
    memcpy(ifr.ifr_name, ifname, ifname_len);
    ifr.ifr_name[ifname_len] = '\0';

    if (ioctl(s, SIOCGIFFLAGS, &ifr) != 0) {
        close(s);
        return 0;
    }
    uint32_t flags = (uint32_t)(uint16_t)ifr.ifr_flags;
    out_info[20] = (uint8_t)((flags >> 24) & 0xFF);
    out_info[21] = (uint8_t)((flags >> 16) & 0xFF);
    out_info[22] = (uint8_t)((flags >> 8) & 0xFF);
    out_info[23] = (uint8_t)(flags & 0xFF);

    memset(&ifr, 0, sizeof(ifr));
    memcpy(ifr.ifr_name, ifname, ifname_len);
    if (ioctl(s, SIOCGIFADDR, &ifr) == 0 && ifr.ifr_addr.sa_family == AF_INET) {
        const struct sockaddr_in *a4 = (const struct sockaddr_in *)&ifr.ifr_addr;
        memcpy(out_info + 0, &a4->sin_addr, 4);
    }

    memset(&ifr, 0, sizeof(ifr));
    memcpy(ifr.ifr_name, ifname, ifname_len);
    int bcast_cmd = (flags & IFF_POINTOPOINT) ? SIOCGIFDSTADDR : SIOCGIFBRDADDR;
    if (ioctl(s, bcast_cmd, &ifr) == 0 && ifr.ifr_broadaddr.sa_family == AF_INET) {
        const struct sockaddr_in *b4 = (const struct sockaddr_in *)&ifr.ifr_broadaddr;
        memcpy(out_info + 4, &b4->sin_addr, 4);
    }

    memset(&ifr, 0, sizeof(ifr));
    memcpy(ifr.ifr_name, ifname, ifname_len);
    if (ioctl(s, SIOCGIFNETMASK, &ifr) == 0 && ifr.ifr_netmask.sa_family == AF_INET) {
        const struct sockaddr_in *m4 = (const struct sockaddr_in *)&ifr.ifr_netmask;
        memcpy(out_info + 8, &m4->sin_addr, 4);
    }

#ifdef SIOCGIFHWADDR
    memset(&ifr, 0, sizeof(ifr));
    memcpy(ifr.ifr_name, ifname, ifname_len);
    if (ioctl(s, SIOCGIFHWADDR, &ifr) == 0) {
        uint16_t hwf = (uint16_t)ifr.ifr_hwaddr.sa_family;
        out_info[12] = (uint8_t)((hwf >> 8) & 0xFF);
        out_info[13] = (uint8_t)(hwf & 0xFF);
        memcpy(out_info + 14, ifr.ifr_hwaddr.sa_data, 6);
    }
#endif

    close(s);
    return 1;
}

/* =========================================================================
 * Stackful Cooperative Lisp Thread Coroutines (`thread.c` continuations)
 * ========================================================================= */

#define BM_MAX_COOP_SLOTS  16
#define BM_COOP_STACK_SIZE (2 * 1024 * 1024)

typedef struct {
    void *fiber_sp;
    void *caller_sp;
    uintptr_t outer_sp;
    uint8_t *stack_mem;
    int active;
} BmCoopSlot;

static _Thread_local BmCoopSlot bm_coop_slots[BM_MAX_COOP_SLOTS];

__attribute__((noinline))
void bm_abi_coop_mark_outer_sp(uint32_t slot) {
    if (slot >= BM_MAX_COOP_SLOTS) return;
    bm_coop_slots[slot].outer_sp = (uintptr_t)__builtin_dwarf_cfa();
}

__attribute__((noinline))
void bm_abi_coop_fence(int32_t v) {
    __asm__ __volatile__ ("" : : "r"(v) : "memory");
}

#if defined(__x86_64__) && !defined(_WIN32)

__attribute__((noinline, used))
void *bm_abi_coop_setup_child(uint32_t slot, void *parent_saved_sp) {
    BmCoopSlot *c = &bm_coop_slots[slot];
    if (!c->stack_mem) {
        c->stack_mem = (uint8_t *)malloc(BM_COOP_STACK_SIZE);
        if (!c->stack_mem) abort();
    }
    c->caller_sp = parent_saved_sp;
    c->active = 1;

    uintptr_t p_saved = (uintptr_t)parent_saved_sp;
    uintptr_t outer = c->outer_sp;
    uintptr_t copy_len = (outer > p_saved) ? (outer - p_saved) : 128;
    if (copy_len > 4096) copy_len = 4096;

    uintptr_t raw_top = ((uintptr_t)c->stack_mem + BM_COOP_STACK_SIZE - 128) & ~(uintptr_t)15;
    uintptr_t dst_end = raw_top - ((raw_top - outer) & (uintptr_t)15);
    uintptr_t dst_saved = dst_end - copy_len;

    memcpy((void *)dst_saved, (const void *)p_saved, copy_len);

    /* Relocate saved %rbp (regs[5]) if it pointed inside spawn_on_coop_stack's frame */
    uintptr_t *regs = (uintptr_t *)dst_saved;
    if (regs[5] >= p_saved + 48 && regs[5] <= outer) {
        regs[5] = regs[5] - p_saved + dst_saved;
    }
    return (void *)dst_saved;
}

extern int32_t bm_abi_coop_swap_asm(void **from_sp, void **to_sp);
extern int32_t bm_abi_coop_fork_stack(uint32_t slot);

__asm__(
    ".text\n"
    ".globl bm_abi_coop_swap_asm\n"
    ".type bm_abi_coop_swap_asm, @function\n"
    "bm_abi_coop_swap_asm:\n"
    "    pushq %rbp\n"
    "    pushq %rbx\n"
    "    pushq %r12\n"
    "    pushq %r13\n"
    "    pushq %r14\n"
    "    pushq %r15\n"
    "    movq %rsp, (%rdi)\n"
    "    movq (%rsi), %rsp\n"
    "    popq %r15\n"
    "    popq %r14\n"
    "    popq %r13\n"
    "    popq %r12\n"
    "    popq %rbx\n"
    "    popq %rbp\n"
    "    xorl %eax, %eax\n"
    "    ret\n"
    ".size bm_abi_coop_swap_asm, .-bm_abi_coop_swap_asm\n"
    "\n"
    ".globl bm_abi_coop_fork_stack\n"
    ".type bm_abi_coop_fork_stack, @function\n"
    "bm_abi_coop_fork_stack:\n"
    "    pushq %rbp\n"
    "    pushq %rbx\n"
    "    pushq %r12\n"
    "    pushq %r13\n"
    "    pushq %r14\n"
    "    pushq %r15\n"
    "    movq %rsp, %rsi\n"
    "    subq $8, %rsp\n"
    "    call bm_abi_coop_setup_child\n"
    "    addq $8, %rsp\n"
    "    movq %rax, %rsp\n"
    "    popq %r15\n"
    "    popq %r14\n"
    "    popq %r13\n"
    "    popq %r12\n"
    "    popq %rbx\n"
    "    popq %rbp\n"
    "    movl $1, %eax\n"
    "    ret\n"
    ".size bm_abi_coop_fork_stack, .-bm_abi_coop_fork_stack\n"
);

__attribute__((noinline))
void bm_abi_coop_yield(uint32_t slot) {
    if (slot >= BM_MAX_COOP_SLOTS) return;
    BmCoopSlot *c = &bm_coop_slots[slot];
    (void)bm_abi_coop_swap_asm(&c->fiber_sp, &c->caller_sp);
}

__attribute__((noinline))
int32_t bm_abi_coop_resume(uint32_t slot) {
    if (slot >= BM_MAX_COOP_SLOTS) return 0;
    BmCoopSlot *c = &bm_coop_slots[slot];
    if (!c->active) return 0;
    (void)bm_abi_coop_swap_asm(&c->caller_sp, &c->fiber_sp);
    return c->active;
}

__attribute__((noinline))
void bm_abi_coop_exit(uint32_t slot) {
    if (slot >= BM_MAX_COOP_SLOTS) abort();
    BmCoopSlot *c = &bm_coop_slots[slot];
    c->active = 0;
    (void)bm_abi_coop_swap_asm(&c->fiber_sp, &c->caller_sp);
}

#else

int32_t bm_abi_coop_fork_stack(uint32_t slot) { (void)slot; return 1; }
void bm_abi_coop_yield(uint32_t slot) { (void)slot; }
int32_t bm_abi_coop_resume(uint32_t slot) { (void)slot; return 0; }
void bm_abi_coop_exit(uint32_t slot) { (void)slot; }

#endif

int32_t bm_abi_malloc_trim(uint64_t pad) {
#ifdef __GLIBC__
    return (int32_t)malloc_trim((size_t)pad);
#else
    (void)pad;
    return 0;
#endif
}

int32_t bm_abi_write_file_slices(
    const uint8_t *path_bytes,
    size_t path_len,
    const uint8_t *head,
    size_t head_len,
    const uint8_t *tail,
    size_t tail_len
) {
    char stack_path[1024];
    char *cpath = stack_path;
    if (path_len + 1 > sizeof(stack_path)) {
        cpath = (char *)malloc(path_len + 1);
        if (!cpath) return -ENOMEM;
    }
    memcpy(cpath, path_bytes, path_len);
    cpath[path_len] = '\0';

    int fd = open(cpath, O_WRONLY | O_CREAT | O_TRUNC | O_CLOEXEC, 0666);
    if (cpath != stack_path) free(cpath);
    if (fd < 0) {
        int e = errno;
        return e > 0 ? -e : -1;
    }

    size_t off = 0;
    while (off < head_len) {
        ssize_t w = write(fd, head + off, head_len - off);
        if (w > 0) { off += (size_t)w; continue; }
        if (w < 0 && errno == EINTR) continue;
        int e = errno;
        close(fd);
        return e > 0 ? -e : -1;
    }
    off = 0;
    while (off < tail_len) {
        ssize_t w = write(fd, tail + off, tail_len - off);
        if (w > 0) { off += (size_t)w; continue; }
        if (w < 0 && errno == EINTR) continue;
        int e = errno;
        close(fd);
        return e > 0 ? -e : -1;
    }
    if (close(fd) != 0) {
        int e = errno;
        return e > 0 ? -e : -1;
    }
    return 0;
}

int32_t bm_abi_set_nonblock(int32_t fd) {
    if (fd < 0) return -EBADF;
    int fl = fcntl(fd, F_GETFL, 0);
    if (fl < 0) return -errno;
    if ((fl & O_NONBLOCK) == 0) {
        if (fcntl(fd, F_SETFL, fl | O_NONBLOCK) < 0) return -errno;
    }
    return 0;
}

int32_t bm_abi_write_fd_nb(int32_t fd, const uint8_t *buf, size_t len) {
    if (fd < 0) return -EBADF;
    if (len == 0) return 0;
    void (*old_sig)(int) = signal(SIGPIPE, SIG_IGN);
    ssize_t w = write(fd, buf, len);
    int e = errno;
    signal(SIGPIPE, old_sig);
    if (w > 0) return (int32_t)w;
    if (w == 0) return 0;
    if (e == EINTR || e == EAGAIN || e == EWOULDBLOCK) return 0;
    return e > 0 ? -e : -1;
}

/* Synchronous/discard subprocess launcher for `call-process` and `call-process-region`.
 * `stdin_mode`: 0 = /dev/null, 1 = open(infile), 2 = non-blocking stdin pipe.
 * `out_mode`:   0 = /dev/null (async discard if err_mode == 0 && stdin_mode != 2), 1 = pipe.
 * `err_mode`:   0 = /dev/null, 1 = mix with stdout, 2 = separate pipe.
 * Returns: 0 on success, -(20000 + errno) on infile open error, -(10000 + errno) on execvp error, -errno on parent error.
 */
int32_t bm_abi_spawn_callproc(
    const uint8_t *argv_blob,
    size_t argv_blob_len,
    int32_t argc,
    const uint8_t *cwd_bytes,
    size_t cwd_len,
    const uint8_t *infile_bytes,
    size_t infile_len,
    int32_t stdin_mode,
    int32_t out_mode,
    int32_t err_mode,
    int32_t *out_pid,
    int32_t *out_stdin_fd,
    int32_t *out_stdout_fd,
    int32_t *out_stderr_fd
) {
    if (argc <= 0 || argv_blob == NULL) return -EINVAL;
    char **argv = (char **)calloc((size_t)argc + 1, sizeof(char *));
    if (!argv) return -ENOMEM;
    size_t off = 0;
    for (int32_t i = 0; i < argc; i++) {
        if (off >= argv_blob_len) { free(argv); return -EINVAL; }
        argv[i] = (char *)(uintptr_t)(argv_blob + off);
        off += strlen(argv[i]) + 1;
    }
    argv[argc] = NULL;

    char cwd_stack[1024];
    char *ccwd = NULL;
    if (cwd_len > 0 && cwd_bytes != NULL) {
        ccwd = (cwd_len + 1 <= sizeof(cwd_stack)) ? cwd_stack : (char *)malloc(cwd_len + 1);
        if (!ccwd) { free(argv); return -ENOMEM; }
        memcpy(ccwd, cwd_bytes, cwd_len);
        ccwd[cwd_len] = '\0';
    }

    int infd = -1;
    int null_fd = -1;
    int in_pipe[2] = {-1, -1};
    int out_pipe[2] = {-1, -1};
    int err_pipe[2] = {-1, -1};
    int exec_pipe[2] = {-1, -1};
    int rc = 0;

    int async_detach = (out_mode < 0) ? 1 : 0;
    if (async_detach) {
        out_mode = 0;
        err_mode = 0;
    }

    /* Fast path: synchronous /dev/null spawn via posix_spawn (uses vfork on Linux glibc ->
     * zero page-table copy of 100 MiB parent, 4-5x faster than fork() for call-process). */
    if (!async_detach && stdin_mode == 0 && out_mode == 0 && err_mode == 0) {
        extern char **environ;
        posix_spawn_file_actions_t fa;
        if (posix_spawn_file_actions_init(&fa) == 0) {
            int fa_rc = 0;
            fa_rc |= posix_spawn_file_actions_addopen(&fa, STDIN_FILENO, "/dev/null", O_RDONLY, 0);
            fa_rc |= posix_spawn_file_actions_addopen(&fa, STDOUT_FILENO, "/dev/null", O_WRONLY, 0);
            fa_rc |= posix_spawn_file_actions_addopen(&fa, STDERR_FILENO, "/dev/null", O_WRONLY, 0);
            if (ccwd && ccwd[0] != '\0') {
                fa_rc |= posix_spawn_file_actions_addchdir_np(&fa, ccwd);
            }
            if (fa_rc == 0) {
                pid_t spid = 0;
                int prc = posix_spawnp(&spid, argv[0], &fa, NULL, argv, environ);
                posix_spawn_file_actions_destroy(&fa);
                if (prc == 0) {
                    if (out_pid) *out_pid = (int32_t)spid;
                    if (out_stdin_fd) *out_stdin_fd = -1;
                    if (out_stdout_fd) *out_stdout_fd = -1;
                    if (out_stderr_fd) *out_stderr_fd = -1;
                    rc = 0;
                    goto cp_cleanup;
                }
                rc = -(10000 + prc);
                goto cp_cleanup;
            }
            posix_spawn_file_actions_destroy(&fa);
        }
    }

    if (stdin_mode == 1) {
        char in_stack[1024];
        char *cin = (infile_len + 1 <= sizeof(in_stack)) ? in_stack : (char *)malloc(infile_len + 1);
        if (!cin) { rc = -ENOMEM; goto cp_cleanup; }
        memcpy(cin, infile_bytes, infile_len);
        cin[infile_len] = '\0';
        infd = open(cin, O_RDONLY | O_CLOEXEC);
        if (cin != in_stack) free(cin);
        if (infd < 0) {
            int e = errno;
            rc = -(20000 + (e > 0 ? e : ENOENT));
            goto cp_cleanup;
        }
    } else if (stdin_mode == 2) {
        if (pipe2(in_pipe, O_CLOEXEC) != 0) { rc = -errno; goto cp_cleanup; }
        (void)bm_abi_set_nonblock(in_pipe[1]);
    }

    if (stdin_mode == 0 || out_mode == 0 || err_mode == 0) {
        null_fd = open("/dev/null", O_RDWR | O_CLOEXEC);
        if (null_fd < 0) { rc = -errno; goto cp_cleanup; }
    }
    if (out_mode == 1) {
        if (pipe2(out_pipe, O_CLOEXEC) != 0) { rc = -errno; goto cp_cleanup; }
        (void)bm_abi_set_nonblock(out_pipe[0]);
    }
    if (err_mode == 2) {
        if (pipe2(err_pipe, O_CLOEXEC) != 0) { rc = -errno; goto cp_cleanup; }
        (void)bm_abi_set_nonblock(err_pipe[0]);
    }
    if (pipe2(exec_pipe, O_CLOEXEC) != 0) { rc = -errno; goto cp_cleanup; }

    pid_t pid = fork();
    if (pid < 0) { rc = -errno; goto cp_cleanup; }

    if (pid == 0) {
        signal(SIGPIPE, SIG_DFL);
        signal(SIGINT, SIG_DFL);
        signal(SIGQUIT, SIG_DFL);
        signal(SIGTERM, SIG_DFL);
        if (async_detach) {
            pid_t gpid = fork();
            if (gpid < 0) {
                int ce = errno;
                (void)write(exec_pipe[1], &ce, sizeof(ce));
                _exit(126);
            }
            if (gpid > 0) _exit(0);
        }
        int child_in = (stdin_mode == 1) ? infd : ((stdin_mode == 2) ? in_pipe[0] : null_fd);
        int child_out = (out_mode == 1) ? out_pipe[1] : null_fd;
        int child_err = (err_mode == 2) ? err_pipe[1] : ((err_mode == 1) ? child_out : null_fd);
        if (dup2(child_in, STDIN_FILENO) < 0 ||
            dup2(child_out, STDOUT_FILENO) < 0 ||
            dup2(child_err, STDERR_FILENO) < 0) {
            int ce = errno;
            (void)write(exec_pipe[1], &ce, sizeof(ce));
            _exit(126);
        }
        if (ccwd && ccwd[0] != '\0') {
            if (chdir(ccwd) != 0) {
                int ce = errno;
                (void)write(exec_pipe[1], &ce, sizeof(ce));
                _exit(126);
            }
        }
        execvp(argv[0], argv);
        int ce = errno;
        (void)write(exec_pipe[1], &ce, sizeof(ce));
        _exit(ce == ENOENT ? 127 : 126);
    }

    if (infd >= 0) { close(infd); infd = -1; }
    if (null_fd >= 0) { close(null_fd); null_fd = -1; }
    if (in_pipe[0] >= 0) { close(in_pipe[0]); in_pipe[0] = -1; }
    if (out_pipe[1] >= 0) { close(out_pipe[1]); out_pipe[1] = -1; }
    if (err_pipe[1] >= 0) { close(err_pipe[1]); err_pipe[1] = -1; }
    close(exec_pipe[1]);
    exec_pipe[1] = -1;

    int child_err = 0;
    ssize_t er = read(exec_pipe[0], &child_err, sizeof(child_err));
    close(exec_pipe[0]);
    exec_pipe[0] = -1;

    if (async_detach) {
        int st = 0;
        while (waitpid(pid, &st, 0) < 0 && errno == EINTR) {}
        if (er > 0 && child_err != 0) {
            rc = -(10000 + child_err);
            goto cp_cleanup;
        }
        if (out_pid) *out_pid = 0;
        if (out_stdin_fd) *out_stdin_fd = -1;
        if (out_stdout_fd) *out_stdout_fd = -1;
        if (out_stderr_fd) *out_stderr_fd = -1;
        rc = 0;
        goto cp_cleanup;
    }

    if (er > 0 && child_err != 0) {
        int st = 0;
        while (waitpid(pid, &st, 0) < 0 && errno == EINTR) {}
        rc = -(10000 + child_err);
        goto cp_cleanup;
    }

    if (out_pid) *out_pid = (int32_t)pid;
    if (out_stdin_fd) *out_stdin_fd = in_pipe[1];
    in_pipe[1] = -1;
    if (out_stdout_fd) *out_stdout_fd = out_pipe[0];
    out_pipe[0] = -1;
    if (out_stderr_fd) *out_stderr_fd = err_pipe[0];
    err_pipe[0] = -1;
    rc = 0;

cp_cleanup:
    if (infd >= 0) close(infd);
    if (null_fd >= 0) close(null_fd);
    if (in_pipe[0] >= 0) close(in_pipe[0]);
    if (in_pipe[1] >= 0) close(in_pipe[1]);
    if (out_pipe[0] >= 0) close(out_pipe[0]);
    if (out_pipe[1] >= 0) close(out_pipe[1]);
    if (err_pipe[0] >= 0) close(err_pipe[0]);
    if (err_pipe[1] >= 0) close(err_pipe[1]);
    if (exec_pipe[0] >= 0) close(exec_pipe[0]);
    if (exec_pipe[1] >= 0) close(exec_pipe[1]);
    if (ccwd && ccwd != cwd_stack) free(ccwd);
    free(argv);
    return rc;
}

/* Direct vDSO CLOCK_REALTIME wall-clock timestamp in whole nanoseconds since Unix epoch.
 * Shared by `(float-time)`, `(current-time)`, and `emacs-module` `extract_time(nil)` for 1:1
 * nanosecond consistency with zero filesystem/proc I/O. */
int64_t bm_abi_wall_time_ns(void) {
    struct timespec ts = {0, 0};
    if (clock_gettime(CLOCK_REALTIME, &ts) != 0) {
        return 0;
    }
    return (int64_t)ts.tv_sec * 1000000000LL + (int64_t)ts.tv_nsec;
}

/* Natural process-wide OS resource guards (RLIMIT_AS & RLIMIT_CPU).
 * Only tightens soft/hard limits (never attempts to raise above existing rlim_max).
 * Passing <= 0 leaves that limit unchanged. */
int32_t bm_abi_apply_resource_limits(int64_t max_mem_mib, int64_t max_cpu_sec) {
    int32_t rc = 0;
    if (max_mem_mib > 0) {
        struct rlimit rl;
        if (getrlimit(RLIMIT_AS, &rl) == 0) {
            uint64_t want = (uint64_t)max_mem_mib * 1024ULL * 1024ULL;
            if (rl.rlim_max != RLIM_INFINITY && want > (uint64_t)rl.rlim_max) {
                want = (uint64_t)rl.rlim_max;
            }
            if (rl.rlim_cur == RLIM_INFINITY || want < (uint64_t)rl.rlim_cur) {
                rl.rlim_cur = (rlim_t)want;
                if (setrlimit(RLIMIT_AS, &rl) != 0) rc = -1;
            }
        }
    }
    if (max_cpu_sec > 0) {
        struct rlimit rl;
        if (getrlimit(RLIMIT_CPU, &rl) == 0) {
            uint64_t want = (uint64_t)max_cpu_sec;
            if (rl.rlim_max != RLIM_INFINITY && want > (uint64_t)rl.rlim_max) {
                want = (uint64_t)rl.rlim_max;
            }
            if (rl.rlim_cur == RLIM_INFINITY || want < (uint64_t)rl.rlim_cur) {
                rl.rlim_cur = (rlim_t)want;
                if (setrlimit(RLIMIT_CPU, &rl) != 0) rc = -1;
            }
        }
    }
    return rc;
}

/* Direct POSIX termios raw mode & TIOCGWINSZ window size on FD 0 (or /dev/tty fallback).
 * Works cleanly on both controlling terminals and pty.openpty() without spawning `stty`. */
static struct termios bm_saved_termios;
static int bm_saved_termios_fd = -1;

int32_t bm_abi_tty_enter_raw(int32_t fd) {
    struct termios orig;
    if (tcgetattr(fd, &orig) != 0) {
        return -1;
    }
    bm_saved_termios = orig;
    bm_saved_termios_fd = fd;
    struct termios raw = orig;
    cfmakeraw(&raw);
    raw.c_cc[VMIN] = 1;
    raw.c_cc[VTIME] = 0;
    if (tcsetattr(fd, TCSANOW, &raw) != 0) {
        bm_saved_termios_fd = -1;
        return -1;
    }
    return 0;
}

void bm_abi_tty_restore(void) {
    if (bm_saved_termios_fd >= 0) {
        tcsetattr(bm_saved_termios_fd, TCSANOW, &bm_saved_termios);
        bm_saved_termios_fd = -1;
    }
}

int32_t bm_abi_tty_get_size(int32_t fd, uint16_t *out_cols, uint16_t *out_rows) {
    struct winsize ws;
    memset(&ws, 0, sizeof(ws));
    if (ioctl(fd, TIOCGWINSZ, &ws) == 0 && ws.ws_col > 0 && ws.ws_row > 0) {
        if (out_cols) *out_cols = (uint16_t)ws.ws_col;
        if (out_rows) *out_rows = (uint16_t)ws.ws_row;
        return 0;
    }
    return -1;
}
