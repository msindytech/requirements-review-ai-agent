# Requirements Review

Generated: 2026-12-06 18:13:06

# Requirements Review: sample_requirements.txt (Smart Home Thermostat)

Total requirements: 10. Requirements with issues: 8.

| ID | Original | Issues | Severity | Suggested Rewrite |
|---|---|---|---|---|
| REQ-001 | The system shall respond to user commands quickly. | 'quickly' is vague and unmeasurable. No verification method. | High | The system shall acknowledge each user command within <X milliseconds> of input under <defined operating conditions>. |
| REQ-002 | The thermostat shall maintain room temperature within 1 degree F of the setpoint. | Measurable and singular. Test conditions (ambient range, settling time) are not stated. | None | No change required. Optional: add conditions, e.g., "...under ambient conditions of <X to Y degrees F>." |
| REQ-003 | The mobile app should be user-friendly. | 'should' is non-binding. 'user-friendly' is subjective and unmeasurable. | High | The mobile app shall enable <defined user task> to be completed by at least <X percent> of test users within <Y minutes> in a usability test. |
| REQ-004 | The system shall log temperature data and shall send alerts to the user. | Compound requirement with two 'shall' statements. Alert trigger and log interval undefined. | Medium | (a) The system shall log temperature data at intervals of <X minutes>. (b) The system shall send an alert to the user within <Y seconds> of <defined alert condition>. |
| REQ-005 | The device shall operate for TBD hours on battery backup. | Unresolved TBD. Duration not measurable. | High | The device shall operate for at least <X hours> on battery backup under <defined load and temperature conditions>. |
| REQ-006 | The system shall update its firmware as needed. | 'as needed' is undefined, so the trigger cannot be verified. No update time or settings-preservation criteria. | High | The system shall support firmware updates initiated by <defined trigger condition>, and shall complete each update within <X minutes> while preserving user settings. |
| REQ-007 | The thermostat shall display the current temperature within 2 seconds of power-on. | Measurable, singular, and verifiable. | None | No change required. |
| REQ-008 | Users can schedule heating and cooling for each day of the week. | 'can' is non-binding. Schedule capacity per day is not defined. | Medium | The system shall allow users to define heating and cooling schedules for each day of the week, with at least <X> independent time periods per day. |
| REQ-009 | The system shall not lose user settings during a power outage. | Negative phrasing. Outage duration and restoration time are not defined. | Medium | The system shall retain all user settings without loss during a power outage of up to <X hours>, and shall restore normal operation within <Y seconds> of power restoration. |
| REQ-010 | The device shall be reliable. | 'reliable' is vague and unmeasurable. No verification method. | High | The device shall achieve a mean time between failures of at least <X hours> under <defined operating conditions>. |

## Summary

- High severity (cannot be verified as written): REQ-001, REQ-003, REQ-005, REQ-006, REQ-010.
- Medium severity (ambiguous, compound, or non-binding): REQ-004, REQ-008, REQ-009.
- No issues: REQ-002, REQ-007.
- Stakeholder decisions are required for all values shown in angle brackets. These are placeholders and are not proposed numbers.
- Rule-based checks flagged 8 requirements. The independent review confirmed all 8 and found no additional issues beyond the vague-term and verification gaps already noted. REQ-002 was rated None.

