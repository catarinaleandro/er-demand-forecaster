# Week 11 evidence

## First regression experiment

We compared a Poisson regression with L2 penalty 0.1 against both seasonal baselines on the same 39 weekly forecast origins and 819 shifts from January 2 through October 1, 2017. The penalty was fixed for this first comparison. At each origin we fitted the model and its preprocessing again using only earlier observed shifts.

Features were weekday and shift together, month, a linear time trend, the arrival count for the same shift one week earlier, and the mean for the same shift across the previous four weeks. The first lag is at least eight hours before forecast issuance even for the final shift of the forecast. All predictions were available. Future weather and realized arrivals during the forecast week were excluded from the inputs.

| Model | MAE | RMSE | Shifts |
| --- | ---: | ---: | ---: |
| Historical average by weekday and shift | 6.2749 | 7.9493 | 819 |
| Regularized Poisson regression | 6.2795 | 8.0421 | 819 |
| Same shift one week earlier | 8.4237 | 10.6429 | 819 |

Errors are in arrivals per eight-hour shift. The weekday-and-shift average remains the benchmark. The largest shift-level deterioration relative to it was during the 16:00 shift, where MAE was 7.286 versus 7.184. Overnight MAE was 4.449 versus 4.564. These breakdowns can be reproduced by grouping the absolute errors from the generated forecast file by target shift hour. This is validation evidence. The final holdout begins October 2, 2017 and was reserved.

The Excel and CSV runs generated identical files. A forecast check changed every arrival count from the test issue time onward and confirmed that all 21 predictions stayed identical. We also checked the last shift's lag values against the four corresponding historical shifts. The comparison ran with Python 3.14.6, pandas 3.0.5, NumPy 2.5.2, scikit-learn 1.9.0, and openpyxl 3.1.5. See the [run command](../../README.md#local-setup).

Implementation and validation runs were prepared with Codex for Catarina. Team review, uncertainty intervals, staffing scenarios, and the dashboard are pending.
