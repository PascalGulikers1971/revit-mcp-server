import runpy
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

import pytest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "pyrevit_extension"
    / "Guli FunForMy.extension"
    / "Guly FunForMe.tab"
    / "Grids.panel"
    / "Grids naar workset.pushbutton"
    / "script.py"
)


@pytest.fixture
def harness(monkeypatch):
    doc = SimpleNamespace(IsWorkshared=True, IsReadOnly=False)
    grids = []
    worksets = [
        SimpleNamespace(Name="Shared Levels and Grids", Id=SimpleNamespace(IntegerValue=7)),
        SimpleNamespace(Name="Workset1", Id=SimpleNamespace(IntegerValue=2)),
    ]
    state = SimpleNamespace(status="Uninitialized", original=[])

    def start():
        state.original = [grid.WorksetId.IntegerValue for grid in grids]
        state.status = "Started"
        return state.status

    def rollback():
        for grid, original in zip(grids, state.original):
            grid.WorksetId.IntegerValue = original
        state.status = "RolledBack"
        return state.status

    def commit():
        state.status = "Committed"
        return state.status

    transaction = Mock()
    transaction.Start.side_effect = start
    transaction.Commit.side_effect = commit
    transaction.RollBack.side_effect = rollback
    transaction.GetStatus.side_effect = lambda: state.status
    element_collector = Mock()
    element_collector.OfCategory.return_value = element_collector
    element_collector.WhereElementIsNotElementType.return_value = grids
    workset_collector = Mock()
    workset_collector.OfKind.return_value = worksets
    db = SimpleNamespace(
        FilteredElementCollector=Mock(return_value=element_collector),
        FilteredWorksetCollector=Mock(return_value=workset_collector),
        BuiltInCategory=SimpleNamespace(OST_Grids="Grids"),
        WorksetKind=SimpleNamespace(UserWorkset="UserWorkset"),
        BuiltInParameter=SimpleNamespace(ELEM_PARTITION_PARAM="Workset"),
        StorageType=SimpleNamespace(Integer="Integer"),
        Transaction=Mock(return_value=transaction),
        TransactionStatus=SimpleNamespace(Started="Started", Committed="Committed"),
    )
    forms = SimpleNamespace(
        alert=Mock(return_value=True),
        SelectFromList=SimpleNamespace(
            show=Mock(return_value="Shared Levels and Grids")
        ),
    )
    logger = Mock()
    revit = SimpleNamespace(doc=doc)
    monkeypatch.setitem(
        sys.modules,
        "pyrevit",
        SimpleNamespace(
            DB=db, forms=forms, revit=revit,
            script=SimpleNamespace(get_logger=lambda: logger),
        ),
    )

    def add_grid(name, workset=2, readonly=False, set_result=True):
        grid = SimpleNamespace(Name=name, WorksetId=SimpleNamespace(IntegerValue=workset))
        parameter = Mock(IsReadOnly=readonly, StorageType="Integer")

        def set_workset(value):
            if set_result:
                grid.WorksetId.IntegerValue = value
            return set_result

        parameter.Set.side_effect = set_workset
        grid.get_Parameter = Mock(return_value=parameter)
        grids.append(grid)
        return grid, parameter

    return SimpleNamespace(
        doc=doc, revit=revit, grids=grids, worksets=worksets,
        transaction=transaction, db=db, forms=forms, logger=logger,
        element_collector=element_collector,
        add_grid=add_grid,
        run=lambda: runpy.run_path(str(SCRIPT), run_name="__main__"),
    )


def test_moves_all_grids_and_leaves_already_assigned_grids(harness):
    first, first_parameter = harness.add_grid("A")
    second, second_parameter = harness.add_grid("B", workset=3)
    existing, existing_parameter = harness.add_grid("C", workset=7)
    harness.run()
    assert [grid.WorksetId.IntegerValue for grid in harness.grids] == [7, 7, 7]
    first_parameter.Set.assert_called_once_with(7)
    second_parameter.Set.assert_called_once_with(7)
    existing_parameter.Set.assert_not_called()
    harness.db.FilteredElementCollector.assert_called_once_with(harness.doc)
    harness.element_collector.OfCategory.assert_called_once_with("Grids")
    harness.element_collector.WhereElementIsNotElementType.assert_called_once()
    harness.transaction.Commit.assert_called_once()
    assert "2 grids verplaatst" in harness.forms.alert.call_args.args[0]


@pytest.mark.parametrize("condition", ["no_document", "not_workshared", "readonly", "no_grids", "no_worksets"])
def test_invalid_document_does_not_start_transaction(harness, condition):
    if condition != "no_grids":
        harness.add_grid("A")
    if condition == "no_document":
        harness.revit.doc = None
    elif condition == "not_workshared":
        harness.doc.IsWorkshared = False
    elif condition == "readonly":
        harness.doc.IsReadOnly = True
    elif condition == "no_worksets":
        harness.worksets.clear()
    harness.run()
    harness.db.Transaction.assert_not_called()
    harness.forms.alert.assert_called_once()


def test_cancel_workset_selection(harness):
    harness.add_grid("A")
    harness.forms.SelectFromList.show.return_value = None
    harness.run()
    harness.db.Transaction.assert_not_called()


def test_cancel_confirmation(harness):
    grid, parameter = harness.add_grid("A")
    harness.forms.alert.return_value = False
    harness.run()
    harness.db.Transaction.assert_not_called()
    parameter.Set.assert_not_called()


def test_readonly_grid_aborts_before_changes(harness):
    harness.add_grid("A")
    harness.add_grid("B", readonly=True)
    harness.run()
    harness.db.Transaction.assert_not_called()
    assert "Er is niets gewijzigd" in harness.forms.alert.call_args.args[0]


@pytest.mark.parametrize("failure", ["missing", "wrong_type"])
def test_invalid_workset_parameter_aborts_before_changes(harness, failure):
    grid, parameter = harness.add_grid("A")
    if failure == "missing":
        grid.get_Parameter.return_value = None
    else:
        parameter.StorageType = "String"
    harness.run()
    harness.db.Transaction.assert_not_called()
    parameter.Set.assert_not_called()
    assert "Er is niets gewijzigd" in harness.forms.alert.call_args.args[0]


def test_already_assigned_grids_do_not_start_transaction(harness):
    harness.add_grid("A", workset=7, readonly=True)
    harness.run()
    harness.db.Transaction.assert_not_called()
    assert "staan al" in harness.forms.alert.call_args.args[0]


@pytest.mark.parametrize("failure", ["false", "exception", "wrong_workset"])
def test_failed_update_rolls_back_prior_updates(harness, failure):
    first, _ = harness.add_grid("A")
    second, parameter = harness.add_grid("B", set_result=False)
    if failure == "exception":
        parameter.Set.side_effect = RuntimeError("Owned by another user")
    elif failure == "wrong_workset":
        parameter.Set.side_effect = None
        parameter.Set.return_value = True
    harness.run()
    assert first.WorksetId.IntegerValue == 2
    assert second.WorksetId.IntegerValue == 2
    harness.transaction.RollBack.assert_called_once()
    harness.transaction.Commit.assert_not_called()
    harness.transaction.Dispose.assert_called_once()
    harness.logger.error.assert_called_once()
    assert "niet opgeslagen" in harness.forms.alert.call_args.args[0]


def test_rolled_back_commit_is_not_reported_as_success(harness):
    grid, _ = harness.add_grid("A")
    harness.transaction.Commit.side_effect = harness.transaction.RollBack
    harness.run()
    assert grid.WorksetId.IntegerValue == 2
    harness.logger.error.assert_called_once()
    assert "niet opgeslagen" in harness.forms.alert.call_args.args[0]
