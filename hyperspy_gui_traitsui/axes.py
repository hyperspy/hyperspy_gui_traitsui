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


import traits.api as t
import traitsui.api as tui

from hyperspy_gui_traitsui.utils import add_display_arg
from hyperspy.misc.utils import ordinal


class _NavigationDimensionsModel(t.HasTraits):
    """Model for per-axis arrow-key navigation controls."""

    def __init__(self, axes_manager, axes, **traits):
        super().__init__(**traits)
        self.axes_manager = axes_manager
        self.axes = list(axes)
        self.supported = (
            axes_manager is not None
            and hasattr(axes_manager, "navigation_dimensions")
            and "navigation_dimensions_changed" in dir(axes_manager.events)
        )
        self._connected = False
        self._syncing = False
        if self.supported:
            for index in range(len(self.axes)):
                self.add_trait(f"selected_{index}", t.Bool(False))
                self.add_trait(f"direction_{index}", t.Str(""))
                self.observe(self._make_observer(index), f"selected_{index}")
            self.sync()

    def _make_observer(self, index):
        def observer(event):
            if self._syncing:
                return
            self._update_selection(index, event.new)

        return observer

    def _set_selected(self, index, value):
        previous = self._syncing
        self._syncing = True
        try:
            self.trait_setq(**{f"selected_{index}": value})
        finally:
            self._syncing = previous

    def _update_selection(self, index, selected):
        dimensions = list(self.axes_manager.navigation_dimensions)
        if selected:
            if index in dimensions:
                return
            if len(dimensions) >= 2:
                self._set_selected(index, False)
                return
            dimensions.append(index)
            dimensions.sort()
        else:
            if index not in dimensions:
                return
            if len(dimensions) <= 1:
                self._set_selected(index, True)
                return
            dimensions.remove(index)
        previous = self._syncing
        self._syncing = True
        try:
            self.axes_manager.navigation_dimensions = tuple(dimensions)
        finally:
            self._syncing = previous
        self.sync()

    def sync(self):
        if not self.supported or self._syncing:
            return
        dimensions = self.axes_manager.navigation_dimensions
        self._syncing = True
        try:
            for index in range(len(self.axes)):
                selected = index in dimensions
                if selected:
                    direction = "←/→" if index == dimensions[0] else "↑/↓"
                else:
                    direction = ""
                values = {
                    f"selected_{index}": selected,
                    f"direction_{index}": direction,
                }
                updates = {
                    name: value
                    for name, value in values.items()
                    if getattr(self, name) != value
                }
                if updates:
                    self.trait_setq(**updates)
        finally:
            self._syncing = False

    def _on_manager_changed(self, obj=None):
        self.sync()

    def connect(self):
        if self.supported and not self._connected:
            self.axes_manager.events.navigation_dimensions_changed.connect(
                self._on_manager_changed, []
            )
            self._connected = True

    def disconnect(self):
        if self._connected:
            self.axes_manager.events.navigation_dimensions_changed.disconnect(
                self._on_manager_changed
            )
            self._connected = False


class _NavigationDimensionsHandler(tui.Handler):
    """Connect a navigation-dimensions model for the lifetime of a view."""

    model = t.Instance(_NavigationDimensionsModel)

    def initialized(self, info):
        self.model.connect()
        super().initialized(info)

    def closed(self, info, is_ok):
        self.model.disconnect()
        super().closed(info, is_ok)


def get_axis_label(axis):
    idx = ordinal(axis.index_in_axes_manager)
    type_ = "navigation" if axis.navigate else "signal"
    label = "{} ({}) axis".format(idx, type_)
    return label


@add_display_arg
def navigation_sliders(obj, title=None, **kwargs):
    """Raises a windows with sliders to control the index of DataAxis

    Parameters
    ----------
    obj : list of DataAxis instances

    """

    class NavigationSliders(t.HasTraits):
        nav_focus = t.Instance(_NavigationDimensionsModel)

    nav = NavigationSliders()
    axes = list(obj)
    axes_manager = axes[0].axes_manager if axes else None
    focus_model = _NavigationDimensionsModel(axes_manager, axes)
    nav.nav_focus = focus_model
    view_tuple = ()
    for index, axis in enumerate(axes):
        name = str(axis).replace(" ", "_")
        nav.add_class_trait(name, axis)
        nav.trait_set([name, axis])
        row_items = []
        if focus_model.supported:
            row_items.extend(
                [
                    tui.Item(f"nav_focus.selected_{index}", label="Arrow keys"),
                    tui.Item(
                        f"nav_focus.direction_{index}",
                        style="readonly",
                        show_label=False,
                    ),
                ]
            )
        row_items.append(
            tui.Item(
                name,
                style="custom",
                editor=tui.InstanceEditor(
                    view=tui.View(
                        tui.Item(
                            "index",
                            show_label=False,
                            # The following is commented out
                            # due to a traits ui bug
                            # editor=tui.RangeEditor(mode="slider"),
                        ),
                    ),
                ),
            )
        )
        view_tuple += (tui.HSplit(*row_items),)

    view = tui.View(
        tui.VSplit(view_tuple),
        title="Navigation sliders" if title is None else title,
        handler=_NavigationDimensionsHandler(model=focus_model),
    )
    nav.trait_view("traits_view", view)
    return nav, {}


def get_navigation_sliders_group(obj):
    """Raises a windows with sliders to control the index of DataAxis

    Parameters
    ----------
    obj : list of DataAxis instances

    """
    axis_group_args = []
    context = {}

    def get_axis_label(axis):
        return (
            axis.name
            if axis.name != t.Undefined
            else f"Axis {axis.index_in_axes_manager}"
        )

    for i, axis in enumerate(obj):
        axis_group_args.append(
            tui.Item(
                f"axis{i}.value",
                label=get_axis_label(axis),
                editor=tui.RangeEditor(
                    low_name=f"axis{i}.low_value",
                    high_name=f"axis{i}.high_value",
                    label_width=28,
                    format_str="%5g",
                    mode="auto",
                ),
            )
        )
        context[f"axis{i}"] = axis

    axis_group = tui.Group(
        *axis_group_args,
        show_border=False,
    )

    return axis_group, context


@add_display_arg
def axis_gui(obj, **kwargs):
    context = {"axis0": obj}
    kwargs = {}
    if hasattr(obj, "parameters_list"):
        kwargs["parameters_list"] = obj.parameters_list
        if hasattr(obj.x, "scale"):
            kwargs["xscale"] = obj.x.scale
    ag = get_axis_group(
        n=0, navigate=obj.navigate, attribs=obj.__dict__.keys(), **kwargs
    )
    obj.trait_view("traits_view", tui.View(ag, title="Axis GUI"))
    return obj, {"context": context}


def get_axis_group(
    n,
    navigate,
    label="",
    attribs=[],
    focus_prefix=None,
    focus_index=None,
    **kwargs,
):
    group_args = [
        tui.Item(f"axis{n}.name"),
        tui.Item(f"axis{n}.size", style="readonly"),
        tui.Item(f"axis{n}.index_in_array", style="readonly"),
        tui.Item(f"axis{n}.low_index", style="readonly"),
        tui.Item(f"axis{n}.high_index", style="readonly"),
        tui.Item(f"axis{n}.units"),
    ]
    cal_args = []
    if "is_binned" in attribs:
        group_args.append(tui.Item(f"axis{n}.is_binned"))
    if navigate:
        group_args.extend(
            [
                tui.Item(
                    f"axis{n}.index",
                    editor=tui.RangeEditor(
                        low_name=f"axis{n}.low_index",
                        high_name=f"axis{n}.high_index",
                        label_width=28,
                        format_str="%i",
                        mode="auto",
                    ),
                ),
                tui.Item(f"axis{n}.value", style="readonly", format_str="%5g"),
            ]
        )
        if focus_prefix is not None and focus_index is not None:
            group_args.extend(
                [
                    tui.Item(
                        f"{focus_prefix}.selected_{focus_index}",
                        label="Arrow keys",
                    ),
                    tui.Item(
                        f"{focus_prefix}.direction_{focus_index}",
                        style="readonly",
                        show_label=False,
                    ),
                ]
            )
    if "scale" in attribs:
        cal_args.extend(
            [
                tui.Item(f"axis{n}.scale"),
                tui.Item(f"axis{n}.offset"),
            ]
        )
    if "_expression" in attribs:
        cal_args.extend(
            [
                tui.Item(f"axis{n}._expression", style="readonly"),
            ]
        )
        for j in range(len(kwargs["parameters_list"])):
            p = kwargs["parameters_list"][j]
            cal_args.extend(
                [
                    tui.Item(f"axis{n}.{p}", label=p),
                ]
            )
        if "xscale" in kwargs.keys():
            cal_args.extend(
                [
                    tui.Item(f"axis{n}.x.scale", label="x scale"),
                    tui.Item(f"axis{n}.x.offset", label="x offset"),
                ]
            )

    if cal_args == []:
        group = tui.Group(
            tui.Group(
                *group_args,
                show_border=True,
            ),
            label=label,
            show_border=True,
        )
    else:
        group = tui.Group(
            tui.Group(
                *group_args,
                show_border=True,
            ),
            tui.Group(
                *cal_args,
                label="Calibration",
                show_border=True,
            ),
            label=label,
            show_border=True,
        )
    return group


@add_display_arg
def axes_gui(obj, **kwargs):
    navigation_axes = list(obj.navigation_axes)
    focus_model = _NavigationDimensionsModel(obj, navigation_axes)
    navigation_index = {id(axis): index for index, axis in enumerate(navigation_axes)}
    context = {"nav_focus": focus_model}
    ag = []
    for n, axis in enumerate(obj._get_axes_in_natural_order()):
        kwargs = {}
        if hasattr(axis, "parameters_list"):
            kwargs["parameters_list"] = axis.parameters_list
            if hasattr(axis.x, "scale"):
                kwargs["xscale"] = axis.x.scale
        axis_focus_index = navigation_index.get(id(axis))
        focus_prefix = (
            "nav_focus"
            if focus_model.supported and axis_focus_index is not None
            else None
        )
        ag.append(
            get_axis_group(
                n,
                label=get_axis_label(axis),
                navigate=axis.navigate,
                attribs=axis.__dict__.keys(),
                focus_prefix=focus_prefix,
                focus_index=axis_focus_index,
                **kwargs,
            )
        )
        context[f"axis{n}"] = axis
    ag = tuple(ag)
    obj.trait_view(
        "traits_view",
        tui.View(
            *ag,
            title="Axes GUI",
            handler=_NavigationDimensionsHandler(model=focus_model),
        ),
    )
    return obj, {"context": context}
