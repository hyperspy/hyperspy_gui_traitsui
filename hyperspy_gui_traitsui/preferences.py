# -*- coding: utf-8 -*-
# Copyright 2007-2026 The HyperSpy developers
#
# This file is part of HyperSpy.
#
# HyperSpy is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# HyperSpy is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with HyperSpy. If not, see <https://www.gnu.org/licenses/#GPL>.


import traitsui.api as tui
from traitsui.menu import CancelButton

from hyperspy_gui_traitsui.buttons import SaveButton
from hyperspy_gui_traitsui.utils import add_display_arg


ResetShortcutsButton = tui.Action(
    name="Reset shortcuts",
    action="reset_shortcuts",
)


class PreferencesHandler(tui.Handler):

    def save(self, info):
        # Removes the span selector from the plot
        info.object.save()
        return True

    def reset_shortcuts(self, info):
        reset_shortcuts = getattr(info.object.Plot, "reset_shortcuts", None)
        if reset_shortcuts is not None:
            reset_shortcuts()


def _reset_shortcuts_buttons():
    """Return the shortcut reset action when supported by HyperSpy."""
    from hyperspy.defaults_parser import preferences

    if hasattr(preferences.Plot, "reset_shortcuts"):
        return [ResetShortcutsButton]
    return []

PREFERENCES_VIEW = tui.View(
    tui.Group(tui.Item('General', style='custom', show_label=False, ),
              label='General'),
    tui.Group(tui.Item('GUIs', style='custom', show_label=False, ),
              label='GUIs'),
    tui.Group(tui.Item('Plot', style='custom', show_label=False, ),
              label='Plot'),
    title='Preferences',
    buttons=[SaveButton, *_reset_shortcuts_buttons(), CancelButton],
    handler=PreferencesHandler,)


@add_display_arg
def preferences_traitsui(obj, **kwargs):
    obj.trait_view("traits_view", PREFERENCES_VIEW)
    return obj, {}


EXSPY_PREFERENCES_VIEW = tui.View(
    tui.Group(tui.Item('EELS', style='custom', show_label=False, ),
              label='EELS'),
    tui.Group(tui.Item('EDS', style='custom', show_label=False, ),
              label='EDS'),
    title='Preferences',
    buttons=[SaveButton, CancelButton],
    handler=PreferencesHandler,)


@add_display_arg
def exspy_preferences_traitsui(obj, **kwargs):
    obj.trait_view("traits_view", EXSPY_PREFERENCES_VIEW)
    return obj, {}
