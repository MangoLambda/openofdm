/* SPDX-License-Identifier: AGPL-3.0-or-later */
/* The page Settings (settings_page.c): in the channel list, and alone from the mod's page (channels --settings) */
#ifndef OPEN_OFDM_SETTINGS_PAGE_H
#define OPEN_OFDM_SETTINGS_PAGE_H
#include "pages.h"
/* PAGE_LIST, PAGE_EXIT, PAGE_WATCH, or what a row starts that needs this program's screen gone */
enum { PAGE_RUN_RECORDINGS = PAGE_EXIT + 1, PAGE_RUN_IQ, PAGE_RUN_PICTURE };
/* watching: a viewer runs, the page lies over its picture */
int settings_page(tg_ui *ui, const page_env_t *env, int watching);
#endif
