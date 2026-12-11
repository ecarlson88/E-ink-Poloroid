/* Shake detection on a D9 wake (Task 8). */
#pragma once

/* Sample SHAKE_SAMPLES readings at 100 Hz and ask shake_is_deliberate (logic.c) whether
 * this was a deliberate shake rather than a knock or a door slam. Logs the samples' peak
 * and how many crossed the threshold, for tuning in Task 8 Step 5. */
bool shake_detect(void);
