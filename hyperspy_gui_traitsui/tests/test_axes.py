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


import numpy as np
import pytest

import hyperspy.api as hs
from hyperspy.axes import AxesManager
from hyperspy_gui_traitsui.axes import navigation_sliders
from hyperspy_gui_traitsui.tests.utils import KWARGS


requires_navigation_dimensions = pytest.mark.skipif(
    not hasattr(AxesManager, "navigation_dimensions"),
    reason="requires the HyperSpy development version with navigation_dimensions",
)


class TestAxes:
    def setup_method(self, method):
        s = hs.signals.Signal1D(np.empty((2, 3, 4)))
        am = s.axes_manager
        am[0].scale = 0.5
        am[0].name = "a"
        am[0].units = "eV"
        am[1].scale = 1000
        am[1].name = "b"
        am[1].units = "meters"
        am[2].scale = 5
        am[2].name = "c"
        am[2].units = "e"
        am.indices = (2, 1)
        self.s = s

    def test_navigation_sliders(self):
        am = self.s.axes_manager
        am.gui_navigation_sliders(**KWARGS)

    def test_axes_manager_gui(self):
        s = self.s
        s.axes_manager.gui(**KWARGS)


def test_non_uniform_axes():
    dict0 = {"scale": 1.0, "size": 2}
    dict1 = {
        "expression": "a / (x+b)",
        "a": 1240,
        "b": 1,
        "size": 3,
        "name": "plumage",
        "units": "beautiful",
        "navigate": False,
    }
    dict2 = {
        "axis": np.arange(4),
        "name": "norwegianblue",
        "units": "ex",
        "navigate": False,
    }
    dict3 = {
        "expression": "a / (x+b)",
        "a": 1240,
        "b": 1,
        "x": dict2,
        "name": "pushing up",
        "units": "the daisies",
        "navigate": False,
    }
    s = hs.signals.Signal2D(np.empty((2, 3, 4, 4)), axes=[dict0, dict1, dict2, dict3])

    s.axes_manager.gui(**KWARGS)

    s2 = hs.signals.Signal1D(np.empty((3, 4, 4, 2)), axes=[dict1, dict2, dict3, dict0])
    s2.axes_manager.gui_navigation_sliders(**KWARGS)
    s2.axes_manager.gui(**KWARGS)


@requires_navigation_dimensions
def test_navigation_sliders_arrow_focus():
    s = hs.signals.Signal1D(np.zeros((2, 3, 4, 5)))
    am = s.axes_manager
    nav = navigation_sliders(am.navigation_axes, display=False)
    model = nav.nav_focus
    assert [
        (getattr(model, f"selected_{i}"), getattr(model, f"direction_{i}"))
        for i in range(3)
    ] == [(True, "←/→"), (True, "↑/↓"), (False, "")]

    model.selected_1 = False
    assert am.navigation_dimensions == (0,)
    assert model.direction_0 == "←/→"

    model.selected_2 = True
    assert am.navigation_dimensions == (0, 2)
    assert model.direction_2 == "↑/↓"

    model.selected_0 = False
    assert am.navigation_dimensions == (2,)
    assert model.direction_2 == "←/→"

    model.selected_1 = True
    assert am.navigation_dimensions == (1, 2)
    model.selected_0 = True
    assert am.navigation_dimensions == (1, 2)
    assert model.selected_0 is False
    model.selected_2 = False
    assert am.navigation_dimensions == (1,)
    model.selected_1 = False
    assert am.navigation_dimensions == (1,)
    assert model.selected_1 is True


@requires_navigation_dimensions
def test_axes_manager_gui_arrow_focus_sync():
    s = hs.signals.Signal1D(np.zeros((2, 3, 4, 5)))
    am = s.axes_manager
    gui = am.gui(toolkit="traitsui", display=False)["traitsui"]
    view = gui.trait_view("traits_view")
    model = view.handler.model
    model.connect()
    try:
        am.navigation_dimensions = (1, 2)
        assert (
            model.selected_0,
            model.direction_0,
        ) == (False, "")
        assert (
            model.selected_1,
            model.direction_1,
        ) == (True, "←/→")
        assert (
            model.selected_2,
            model.direction_2,
        ) == (True, "↑/↓")
        model.selected_1 = False
        assert am.navigation_dimensions == (2,)
        assert model.direction_2 == "←/→"
    finally:
        model.disconnect()
