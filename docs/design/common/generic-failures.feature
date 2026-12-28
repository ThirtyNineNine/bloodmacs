Feature: Shared Generic Failure, Recovery, Scale, and Safety Scenarios
  Reusable Gherkin 3 behavioral scenarios referenced across all technology
  specifications via `common/generic-failures.feature#<TAG>` to prevent
  duplication of universal failure classes.

  @bad @recovery @GEN-NET-01
  Scenario: Upstream host unreachable or DNS resolution fails
    Given a connection profile targets an upstream host whose DNS resolution or TCP handshake fails
    When the user opens the Inspector or triggers a remote read
    Then the Inspector reports "network_unreachable" with the exact failing endpoint and reason
    And zero partial or stale fake records are emitted as live upstream data

  @bad @recovery @GEN-NET-02
  Scenario: Isolated tunnel or VPN drops mid-session and reconnects cleanly
    Given an active Inspector session is connected through a per-Inspector isolated tunnel with cached data in RAM
    When the isolated tunnel drops mid-session
    Then the Inspector marks the connection status as "tunnel_disconnected" without altering host-wide networking
    And all previously cached RAM snapshots remain readable until the user reconnects or closes the session

  @bad @security @GEN-AUTH-01
  Scenario: Credential vault is locked or secret entry is missing
    Given the configured external or internal credential vault is locked or lacks the referenced secret key
    When the user attempts to open a connection
    Then the system fails closed before opening any network socket and reports "vault_secret_unavailable"
    And zero plaintext credentials are written to logs, error banners, or workspace history

  @bad @security @GEN-AUTH-02
  Scenario: Upstream rejects expired or invalid credentials
    Given the upstream service rejects authentication due to invalid or expired credentials
    When the user attempts to connect or refresh an Inspector
    Then the Inspector reports "authentication_failed" without infinite retry loops
    And zero prior cached workspace state is corrupted or discarded

  @bad @GEN-PERM-01
  Scenario: Partial permission denial surfaces explicit per-object status without aborting readable siblings
    Given the authenticated identity can read sibling resource "A" but lacks permission on resource "B"
    When the Inspector enumerates or fetches both resources
    Then resource "A" returns complete typed data and metadata
    And resource "B" is reported with an explicit "permission_denied" status rather than silently omitted

  @bad @GEN-FS-01
  Scenario: Target file or directory is missing or deleted concurrently
    Given a local or remote path referenced by an Inspector no longer exists on the target filesystem
    When the user opens or refreshes that path
    Then the Inspector reports "path_not_found" with the exact missing path
    And previously opened sibling views and cached samples stay intact

  @bad @security @GEN-FS-02
  Scenario: Target file or directory is unreadable due to OS permissions
    Given the current user lacks read permission on a target file or directory
    When the Inspector attempts to inspect that path
    Then the Inspector reports "file_permission_denied" without crashing or escalating privileges silently
    And readable sibling entries remain fully accessible

  @bad @recovery @GEN-TIMEOUT-01
  Scenario: Upstream read exceeds technology timeout and preserves previous cached step
    Given pipeline step 1 holds a valid cached sample in Supervisor RAM
    And a subsequent upstream read exceeds the Inspector's configured technology timeout
    When the timeout expires
    Then the Inspector reports "technology_timeout_exceeded" with the failing operation summary
    And pipeline step 1 retains its cached sample untouched

  @recovery @GEN-CANCEL-01
  Scenario: User cancels an in-flight read or streaming operation cleanly
    Given a long-running query, profile, or stream read is active in the background
    When the user triggers cancel
    Then the Inspector dispatches an upstream abort signal or closes the active cursor cleanly
    And interactive input remains unblocked with zero corrupted partial records committed

  @scale @GEN-SCALE-01
  Scenario: Massive source stays within O(viewport) memory and respects global Supervisor RAM ceiling
    Given a target source exceeds 10 GB in size or 10000000 records
    When the user opens, scrolls, or samples the source under default bounded settings
    Then memory consumption stays bounded to the active viewport and cached sample within the Supervisor RAM ceiling
    And if an explicit full collect approaches the global RAM ceiling, the Supervisor halts cleanly with an explicit limit notice and preserves collected prefix data

  @bad @edge @GEN-PARSE-01
  Scenario: Malformed or poison-pill record is surfaced explicitly without aborting valid neighbors
    Given a stream, table, or archive contains 1 malformed or undecodable record alongside valid records
    When the Inspector reads that batch
    Then all valid records emit complete typed data normally
    And the malformed record is emitted with an explicit "decode_error" marker and raw byte/offset metadata instead of silently dropped

  @bad @security @GEN-RO-01
  Scenario: Mutating action is refused inside a Read-Only Inspector with zero upstream side effects
    Given an active Read-Only Inspector session
    When the user or an external caller attempts to execute a write, delete, or state-changing command through the Inspector
    Then the Inspector refuses execution with a "read_only_policy_violation" notice pointing to the paired Mutator
    And zero upstream state mutations occur

  @bad @recovery @GEN-POLL-01
  Scenario: Live delta tracker pauses automatically after consecutive upstream failures
    Given a live delta telemetry tracker has already recorded snapshots in Supervisor RAM
    When 3 consecutive refresh ticks fail due to timeout or upstream errors
    Then the Inspector pauses background polling automatically and displays "tracker_paused_after_failures"
    And all previously recorded RAM snapshots remain intact for inspection
