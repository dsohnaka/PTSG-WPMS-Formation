# ============================================================================
# wpms_phase7b_check.tcl — OUTSIDE WPMS: the five-minute board check of Phase
# 7b-1 (reports/phase7b_switch.md §4), on the 50 MHz image with wpms_switch
# RH004, right after programming (the test origin playing). One deliberately
# refused GO (SWEEP with P = 9), its code, the OWNER disarm, then everything
# cleared and the staged sweep word put back. The sound must not change.
#   quartus_stp -t host/wpms_phase7b_check.tcl > check_7b.log
# The same transactions run in RTL-SIM: cosim_switch.py --case board7b.
# License: MIT (Layer 3 tooling; not part of the WPMS design).
# ----------------------------------------------------------------------------
# REVISION HISTORY(RH)
# 001 2026-12-17       Claude Code   Add : First version (Phase 7b-1).
# ============================================================================
source [file join [file dirname [info script]] wpms_issp_host.tcl]
wpms_open
proc chk {what got want} {
    puts [format "  %-34s %08X   expected %08X   %s" $what $got $want [expr {$got == $want ? "ok" : "DIFFERENT"}]]
}
chk {CONFIG (N_MIN in [31:24])} [wpms_q 0x002 CONFIG] 0x2003F081
set g0 [wpms_q 0x009 GO_SEQ]
set r0 [wpms_q 0x030 REJECT0]
set sw [wpms_q 0x292 SWEEP_ACTIVE]
wpms_w 0x290 0x00000009 "SWEEP = {P = 9}"
wpms_w 0x291 0x40000000 "SWEEP_COMMIT: arm"
wpms_w 0x008 0x00000001 "GO: to be refused, 0x15 detail 3"
chk {LAST_REJECT} [wpms_q 0x038 LAST_REJECT] 0x00000315
chk {REJECT[0] - before} [expr {[wpms_q 0x030 REJECT0] - $r0}] 1
chk {GO_SEQ - before} [expr {[wpms_q 0x009 GO_SEQ] - $g0}] 0
chk {SWEEP_COMMIT (armed, frozen)} [wpms_q 0x291 SWEEP_COMMIT] 0x40000000
wpms_w 0x020 [wpms_q 0x020 OWNER] "OWNER, the same value: disarms"
chk {SWEEP_COMMIT (disarmed)} [wpms_q 0x291 SWEEP_COMMIT] 0x00000000
wpms_w 0x290 $sw "SWEEP staged = the word in effect again"
wpms_w 0x038 0xFFFFFFFF "LAST_REJECT cleared"
wpms_w 0x030 0xFFFFFFFF {REJECT[0] cleared}
chk {LAST_REJECT} [wpms_q 0x038 LAST_REJECT] 0
chk {REJECT[0]} [wpms_q 0x030 REJECT0] 0
chk {SWEEP_ACTIVE (unchanged)} [wpms_q 0x292 SWEEP_ACTIVE] $sw
wpms_close
