# Week 14 evidence

## Historical dashboard

The historical view uses the residual-calibrated intervals from Week 13. The selected week displays 21 eight-hour shifts with the point forecast, lower and upper prediction bounds, and observed arrivals. Users can switch between boosting and the weekday-and-shift baseline. A table exposes the same chart values.

The staffing controls use the three capacities and four cost ratios tested in the simulation. Four policies are ranked by relative cost for the selected week and for all 567 validation shifts. The dashboard shows the high-demand upper-bound misses and describes the cost units and capacity assumption. The generated view contains only the available validation origins, March 27 through September 25, 2017. The final holdout remains reserved.

The HTML export was generated from the validation interval CSV. Automated checks verified that all 27 week choices expose 21 shifts and that model, week, capacity, and cost changes update the expected table or chart state. The default simulation reproduced the boosting point policy cost of 599.4. At capacity 12, changing the cost ratio from 3:1 to 5:1 changed the leading policy from the weekday-and-shift point forecast to the boosting point forecast. These checks ran on the data and with a simulated DOM. The live Streamlit launcher and visual browser layout still need a run on the presentation machine.

See the [run and offline export commands](../../README.md#local-setup). Keep the generated HTML local because it includes shift-level validation outcomes. Implementation and verification were prepared with Codex for Catarina. Team review is pending.
