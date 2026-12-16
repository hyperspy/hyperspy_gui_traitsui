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

import sys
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
        "platform_shortcuts",
        "modifier_dims_01",
        "modifier_dims_23",
        "modifier_dims_45",
        "dims_024_increase",
        "key_toggle_log",
        "key_widget_increase",
        "key_toggle_residual",
    )
    original = {name: getattr(plot, name) for name in names}
    original_cmap = plot.cmap_signal
    try:
        preset = "macos" if sys.platform == "darwin" else "standard"
        plot.trait_set(
            platform_shortcuts=preset,
            modifier_dims_01="ctrl",
            dims_024_increase="d",
            key_toggle_log="g",
            key_widget_increase="=",
            key_toggle_residual="z",
        )
        plot.cmap_signal = "magma"

        PreferencesHandler().reset_shortcuts(SimpleNamespace(object=hs.preferences))

        expected = (
            ("shift", "alt+shift", "ctrl+shift")
            if sys.platform == "darwin"
            else ("shift", "ctrl", "alt")
        )
        assert plot.platform_shortcuts == "auto"
        assert (
            plot.modifier_dims_01,
            plot.modifier_dims_23,
            plot.modifier_dims_45,
        ) == expected
        assert plot.dims_024_increase == "right"
        assert plot.key_toggle_log == "l"
        assert plot.key_widget_increase == "+"
        assert plot.key_toggle_residual == "d"
        assert plot.cmap_signal == "magma"
    finally:
        plot.platform_shortcuts = original["platform_shortcuts"]
        plot.trait_set(
            **{
                name: original[name]
                for name in names
                if name != "platform_shortcuts"
            }
        )
        plot.cmap_signal = original_cmap
