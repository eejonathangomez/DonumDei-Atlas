# DORY-C34 keyboard automation lessons (2026-12-01 PST)

Authority: documentation only. Does not authorize READY, STOP release, or guest mutation.

## Failed approach (do not repeat as primary delivery)

Host `SendKeys` / focus automation into Hyper-V **basic-session** `vmconnect` for lengthy guest validation commands.

### Observed failure modes

1. **Cursor steals foreground** — after AppActivate/SetForegroundWindow/click on `vmconnect`, foreground remained `Cursor` (`Chrome_WidgetWin_1`). `SendKeys` targets the foreground window, so host API “success” ≠ guest TTY delivery (Founder saw truncated probe text in chat: `cho DORY-C34-PROBE-…C2E8`).
2. **Guest delivery unverified** — full `guest_r2_validate.sh` inject reported COMPLETE without Founder-visible guest execution evidence.
3. **PostMessage to `IHWindowClass`** — attempted to bypass foreground steal; guest appearance of markers remained **UNVERIFIED**.
4. **Console UI hide** — `vmconnect` process survived while main window lost `WS_VISIBLE` (Founder perceived sudden close). No process crash/WER; restore via `ShowWindow` succeeded without VM restart.
5. **No host-readable guest evidence** — Guest Service Interface disabled; `Copy-VMFile` fails; validation execution remains **UNKNOWN** from host alone.

## Reusable Breadmaker rule

Founder must never be required to manually type lengthy guest validation commands. Prefer:

1. **Offline companion ISO** with wrapper + pinned payload copies (distinct label; never mutate approved R2 ISO), Founder auth + one short command; or
2. Qualified console paste/injection **only after** a Founder-confirmed probe marker in the **guest** console (not chat).

Do not treat host SendKeys/PostMessage completion as validation evidence.
