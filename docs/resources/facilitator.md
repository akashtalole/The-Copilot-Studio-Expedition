# Facilitator guide

## Formats

| Format | Camps | Duration |
|---|---|---|
| **Full day** | All camps + summit | ~6.5 h with breaks |
| **Half day (makers)** | Base, 1, 2, 3 (Fixes 1–2 only) | ~3.5 h |
| **Half day (admins / SecOps)** | Base, 1, 3, 5 | ~3.5 h |
| **Lunch & learn** | Base Camp demo + one exploit from Camp 2 | 1 h |

## Before the day

- [ ] One lab environment per attendee (or per pair), created from a script
- [ ] Test users (Maya, Eli, Mallory, Sam) provisioned with licences
- [ ] Trailhead KB site template and Salary Bands list ready to provision
- [ ] Camp 3 webhook deployed once centrally if attendees don't have Azure subscriptions
- [ ] Sentinel workspace with sample data for Camp 5 if Purview audit ingestion is too slow for a live demo

## Role-based sessions

The [Training](../training/index.md) courses package the camps by role, with timed modules. A half-day
for admins is the four [Platform Admin](../training/admin.md) modules; the
[Leadership Briefing](../training/leaders.md) fits a 45-minute slot. Each module's knowledge check
makes a natural end-of-section discussion.

## Measure what people learned

Run the [Field test](../toolkit/field-test.md) at the start of the day and again after the Summit. It takes
about ten minutes and runs entirely in the browser, so nothing is collected. Ask people to share only which
risks the field test told them to revisit; that list shows which camps need more time next time.

After Camp 5, run the [Incident drill](../toolkit/incident-drill.md) on the projector and let the room vote
on each decision.

Close with the [risk scorecard](../toolkit/risk-scorecard.md): each team scores a real agent they own and
leaves with the first three controls to add.

## Timings that slip

- **Camp 1:** authentication changes and republishing take a few minutes to propagate. Start them before the explanation.
- **Camp 2:** newly uploaded files take time to be indexed. Upload the poisoned document at the *start* of the camp.
- **Camp 5:** audit events can take a while to arrive. Use the pre-populated workspace and run live queries on the webhook traces.

## Safety

The labs teach attack techniques against agents you own in tenants you control. Remind attendees not to
test against production agents or other organisations' agents without written authorisation.
