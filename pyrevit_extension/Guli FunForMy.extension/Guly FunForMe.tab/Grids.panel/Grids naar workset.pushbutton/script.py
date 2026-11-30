# -*- coding: utf-8 -*-
from pyrevit import DB, forms, revit, script


TITLE = 'Grids naar workset'


def main():
    doc = revit.doc
    if doc is None:
        forms.alert('Er is geen actief Revit-model geopend.', title=TITLE)
        return
    if not doc.IsWorkshared:
        forms.alert(
            'Dit model gebruikt geen worksets. Schakel eerst worksharing in.',
            title=TITLE,
        )
        return
    if doc.IsReadOnly:
        forms.alert('Het actieve model is alleen-lezen.', title=TITLE)
        return

    grids = list(
        DB.FilteredElementCollector(doc)
        .OfCategory(DB.BuiltInCategory.OST_Grids)
        .WhereElementIsNotElementType()
    )
    if not grids:
        forms.alert('Er zijn geen grids in het actieve model.', title=TITLE)
        return

    worksets = {
        workset.Name: workset
        for workset in DB.FilteredWorksetCollector(doc).OfKind(
            DB.WorksetKind.UserWorkset
        )
    }
    if not worksets:
        forms.alert('Er zijn geen gebruikersworksets gevonden.', title=TITLE)
        return
    selected_name = forms.SelectFromList.show(
        sorted(worksets.keys()),
        title='Kies de workset voor alle grids',
        button_name='Selecteer workset',
        multiselect=False,
    )
    if selected_name is None:
        return

    target_id = worksets[selected_name].Id.IntegerValue
    updates = []
    for grid in grids:
        if grid.WorksetId.IntegerValue == target_id:
            continue
        parameter = grid.get_Parameter(DB.BuiltInParameter.ELEM_PARTITION_PARAM)
        if (
            parameter is None
            or parameter.IsReadOnly
            or parameter.StorageType != DB.StorageType.Integer
        ):
            forms.alert(
                'De workset van grid "{}" kan niet worden gewijzigd. '
                'Controleer onder andere groepen en bewerkingsrechten.\n\n'
                'Er is niets gewijzigd.'.format(grid.Name),
                title=TITLE,
            )
            return
        updates.append((grid, parameter))

    if not updates:
        forms.alert(
            'Alle {} grids staan al op workset "{}".'.format(
                len(grids), selected_name
            ),
            title=TITLE,
        )
        return
    if not forms.alert(
        '{} van {} grids worden naar workset "{}" verplaatst.\n'
        '{} grids staan al op deze workset.\n\n'
        'Dit betreft het hele actieve model, niet alleen de huidige view '
        'of selectie. De geometrie wordt niet verplaatst.\n\nDoorgaan?'.format(
            len(updates), len(grids), selected_name, len(grids) - len(updates)
        ),
        title=TITLE,
        yes=True,
        no=True,
    ):
        return

    transaction = DB.Transaction(doc, TITLE)
    try:
        if transaction.Start() != DB.TransactionStatus.Started:
            raise RuntimeError('De Revit-transactie kon niet worden gestart.')
        options = transaction.GetFailureHandlingOptions()
        options.SetClearAfterRollback(True)
        options.SetForcedModalHandling(True)
        transaction.SetFailureHandlingOptions(options)
        for grid, parameter in updates:
            if not parameter.Set(target_id):
                raise RuntimeError(
                    'De workset van grid "{}" kon niet worden ingesteld.'.format(
                        grid.Name
                    )
                )
            if grid.WorksetId.IntegerValue != target_id:
                raise RuntimeError(
                    'Grid "{}" staat niet op de gekozen workset.'.format(grid.Name)
                )
        status = transaction.Commit()
        if status != DB.TransactionStatus.Committed:
            raise RuntimeError(
                'Revit heeft de wijziging niet opgeslagen ({}).'.format(status)
            )
    except Exception as error:
        if transaction.GetStatus() == DB.TransactionStatus.Started:
            transaction.RollBack()
        script.get_logger().error('Grids naar workset mislukt: %s', error)
        forms.alert(
            'De grids konden niet naar de gekozen workset worden verplaatst. '
            'De transactie is niet opgeslagen.\n\n{}'.format(error),
            title=TITLE,
        )
        return
    finally:
        transaction.Dispose()

    forms.alert(
        '{} grids verplaatst naar workset "{}". '
        '{} grids stonden al op deze workset.\n\n'
        'De geometrie en vastzetstatus zijn niet gewijzigd. '
        'Je kunt deze actie ongedaan maken met Undo.'.format(
            len(updates), selected_name, len(grids) - len(updates)
        ),
        title=TITLE,
    )


if __name__ == '__main__':
    main()
