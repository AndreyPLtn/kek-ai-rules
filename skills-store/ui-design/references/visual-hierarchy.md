# Visual hierarchy and composition

Use when creating/refining composition or diagnosing competing emphasis. Evaluate decisions against
the task and established product language; these are reasoning criteria, not a house aesthetic.

## Establish an attention order

Identify what the user must understand first, what supports a decision and what can be inspected later.
The focal point may be a result, status, search field, comparison or action. Judge the visible region
and meaningful subregions such as a dialog; do not enforce one bright button across an entire product.

Visual weight depends on size, contrast, saturation, position, surrounding space, imagery and motion.
A large subdued block can outweigh a small saturated action. Inspect the complete screen: individually
reasonable components may collectively compete. Reduce unnecessary competing signals before adding
more emphasis to the intended focal point. Keep necessary alerts and keyboard focus perceivable.

Distinguish action emphasis, intent and state. A selected tab or active filter communicates context;
it need not look like the next recommended action. An infrequent destructive action can be quiet in
a row and prominent inside its confirmation dialog. Use established variants consistently rather
than assigning the strongest treatment to every enabled or currently selected control.

## Typography and content

- Give headings, body, labels and supporting metadata clear roles. Use a coherent size/weight/line
  height relationship, preserving semantic heading order independently of visual size.
- Keep secondary text readable. Lower priority does not mean tiny text or insufficient contrast.
  Preserve existing brand type; adding a display face is justified by a requested visual direction,
  not a universal demand to avoid common fonts.
- Check realistic lengths, localization and wrapping. A huge title, long identifier or translated
  button should not consume the task area. Truncate only with access to important full values.
- Align comparable numeric values and format units, dates and precision consistently. Use tabular
  numerals when helpful for scanning; do not change domain meaning to make columns visually neat.

## Space, grouping and surfaces

Make relationships visible through proximity, alignment and shared structure. Inside-group spacing
and between-group spacing should communicate grouping. Follow existing spacing primitives rather
than forcing an arbitrary grid on every component.

Use cards, borders, backgrounds and shadows to convey actual grouping or layer boundaries. Nested
cards and repeated decorative icons can add noise; removing every boundary can make dense content
harder to scan. Compare a simpler grouping with the current structure and preserve useful distinctions.

Choose density for the task and device. Repeated structured fields may benefit from a compact table;
variable narrative content may suit a list or cards. Preserve comparison, field labels and discoverable
actions. A wide professional display and a small touch screen need different space tradeoffs.

## Finish with intent

Keep illustrations, strong color, motion and distinctive details where they help explain the product
or guide attention. A gradient, serif heading, rounded card or minimal palette is neither a defect
nor an automatic improvement. Preserve good existing decisions; visual novelty is not acceptance.

Compare the result with the agreed task and hierarchy. Ask what is noticed first, whether supporting
information is reachable, which elements compete, and whether emphasis changes appropriately with
state. Treat predicted user attention as a design hypothesis until tested with people.

Reference: [Carbon action variants](https://www.carbondesignsystem.com/building-blocks/core/components/button/guidelines).
Its component-specific conventions are examples, not mandatory rules for other design systems.
