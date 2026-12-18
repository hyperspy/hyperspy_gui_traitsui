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

from types import SimpleNamespace

import pytest

import hyperspy.api as hs
from hyperspy_gui_traitsui.preferences import PREFERENCES_VIEW, PreferencesHandler


requires_reset_shortcuts = pytest.mark.skipif(
    not hasattr(hs.preferences.Plot, "reset_shortcuts"),
    reason="requires the HyperSpy development version with reset_shortcuts",
)


@requires_reset_shortcuts
def test_preferences_view_has_reset_shortcuts_button():
    actions = [(button.name, button.action) for button in PREFERENCES_VIEW.buttons]
    assert ("Reset shortcuts", "reset_shortcuts") in actions


@requires_reset_shortcuts
def test_reset_shortcuts_action_restores_defaults_only():
    plot = hs.preferences.Plot
    names = (
        "key_navigation_left",
        "key_navigation_dimension_right",
        "key_toggle_log",
        "key_widget_increase",
        "key_toggle_residual",
    )
    original = {name: getattr(plot, name) for name in names}
    original_cmap = plot.cmap_signal
    try:
        plot.trait_set(
            key_navigation_left="ctrl+h",
            key_navigation_dimension_right="alt+j",
            key_toggle_log="g",
            key_widget_increase="=",
            key_toggle_residual="z",
        )
        plot.cmap_signal = "magma"

        PreferencesHandler().reset_shortcuts(SimpleNamespace(object=hs.preferences))

        assert plot.key_navigation_left == "shift+left"
        assert plot.key_navigation_dimension_right == "ctrl+shift+right"
        assert plot.key_toggle_log == "l"
        assert plot.key_widget_increase == "+"
        assert plot.key_toggle_residual == "d"
        assert plot.cmap_signal == "magma"
    finally:
        plot.trait_set(**original)
        plot.cmap_signal = original_cmap
