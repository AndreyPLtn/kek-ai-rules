# Record and replay interactions

Use when a task depends on how an interface responds over time or to user input. Select the
transitions that affect the task. Work with repeatable data and authorized interactions.

## Describe one transition at a time

Record the initial state and focused element, input, visible response, resulting state and focus.
Include the way back and what must persist. Use the same sequence on the reference and the port.

### Synthetic example with a keyboard-operated disclosure

| Start | Input | Observable result |
| --- | --- | --- |
| Details button focused | Enter | Details expand, the button announces the expanded state and retains focus |
| Details visible | Tab | Focus moves to the first link in the details |
| Link focused | Shift+Tab, then Space | Focus returns to the button and details collapse |
| Details hidden | Tab | Focus moves past the hidden links |

Derive expected outcomes from the actual task. Check keyboard, pointer and touch where supported. Verify
that essential actions remain reachable without hover. Check the focus destination when a layout
change removes the original trigger.

## Check motion separately from settled images

For relevant load, scroll or input effects, observe the trigger, affected element, start and end
states, sequence and interruption behavior. When timing matters, use available frame captures,
browser timelines or measurements. Distinguish declared durations from observed timing. Identify
effects that block input, reset scroll or continue after dismissal.

Replay the affected path with reduced motion when applicable. Verify that cues, final state and
focus survive shortened or skipped transitions. If motion could only be inferred, label it and
report what remains untested. A matching final frame cannot establish the transition.
