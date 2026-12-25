/* Example 4 from the forecasting video: ice cream sales, 36 months.
   Runs in SAS OnDemand for Academics or any SAS with SAS/ETS (PROC ESM). */

/* 1. Load the data */
data shop;
  input sales @@;
  month = intnx('month', '01JAN2024'd, _n_-1);
  format month monyy7.;
datalines;
46 56 64 78 98 116 117 112 95 81 67 45
58 64 71 85 106 122 132 128 112 85 77 57
65 76 92 114 120 143 156 154 127 111 95 75
;
run;

/* 2. Plot it: look for trend and seasonality */
proc sgplot data=shop;
  series x=month y=sales / markers;
run;

/* 3 and 4. Same procedure, three candidate models */
proc esm data=shop lead=12 outfor=fcst1 outstat=stat1 plot=forecasts;
  id month interval=month;
  forecast sales / model=simple;        /* level only */
run;
proc esm data=shop lead=12 outfor=fcst2 outstat=stat2 plot=forecasts;
  id month interval=month;
  forecast sales / model=linear;        /* level + trend */
run;
proc esm data=shop lead=12 outfor=fcst outstat=stat3 plot=forecasts;
  id month interval=month;
  forecast sales / model=addwinters;    /* trend + seasonality */
run;

/* 5. Compare the error: the lowest RMSE wins */
data all;
  length model $12;
  set stat1(in=a) stat2(in=b) stat3(in=c);
  if a then model = 'simple';
  else if b then model = 'linear';
  else model = 'addwinters';
run;
proc print data=all;
  var model rmse;
run;

/* 6. Read the forecast and its 95% range */
proc print data=fcst;
  where month >= '01JAN2027'd;
  var month predict lower upper;
run;
