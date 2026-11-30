"""Compatibility shim for the pyrevit.DB namespace used by the project."""


class BuiltInCategory:
    OST_Levels = "OST_Levels"
    OST_Walls = "OST_Walls"
    OST_Rooms = "OST_Rooms"
    OST_Doors = "OST_Doors"
    OST_Windows = "OST_Windows"
    OST_TitleBlocks = "OST_TitleBlocks"
    OST_Sheets = "OST_Sheets"
    OST_Floors = "OST_Floors"
    OST_Roofs = "OST_Roofs"
    OST_Columns = "OST_Columns"
    OST_Beams = "OST_Beams"
    OST_StructuralColumns = "OST_StructuralColumns"
    OST_StructuralFraming = "OST_StructuralFraming"


class FailureSeverity:
    Error = "Error"
    Warning = "Warning"


class FailureProcessingResult:
    ProceedWithRollBack = "ProceedWithRollBack"
    Continue = "Continue"


class ElementId:
    def __init__(self, value):
        self.Value = value
        self.IntegerValue = int(value)


class XYZ:
    def __init__(self, x, y, z=0.0):
        self.X = x
        self.Y = y
        self.Z = z


class ViewSchedule:
    @staticmethod
    def CreateSchedule(doc, cat_id):
        raise NotImplementedError("pyRevit DB shim does not implement view schedule creation")


class ViewSheet:
    @staticmethod
    def Create(doc, title_block_id):
        raise NotImplementedError("pyRevit DB shim does not implement sheet creation")


class FilteredElementCollector:
    def __init__(self, doc):
        self.doc = doc

    def OfCategory(self, category):
        return self

    def OfClass(self, class_type):
        return self

    def WhereElementIsNotElementType(self):
        return self

    def ToElements(self):
        return []


class SectionType:
    Body = "Body"


class ImageExportOptions:
    def __init__(self):
        self.ZoomType = None
        self.PixelSize = 300
        self.ExportRange = None
        self.HLRandWFViewsFileType = None


class ZoomFitType:
    FitToPage = "FitToPage"


class ExportRange:
    SetOfViews = "SetOfViews"


class ImageFileType:
    PNG = "PNG"
    JPG = "JPG"


class ViewSet:
    def insert(self, *args, **kwargs):
        return None

    def Insert(self, *args, **kwargs):
        return None


class Document:
    pass


class Element:
    Name = None


class FamilySymbol:
    pass


class FamilyPlacementType:
    OneLevelBasedHosted = "OneLevelBasedHosted"


class Transaction:
    def __init__(self, doc, name):
        self.doc = doc
        self.name = name
        self.started = False
        self.ended = False

    def Start(self):
        self.started = True

    def Commit(self):
        self.ended = True

    def RollBack(self):
        self.ended = True

    def HasStarted(self):
        return self.started

    def HasEnded(self):
        return self.ended


class IFailuresPreprocessor:
    def PreprocessFailures(self, failuresAccessor):
        return None


class FamilyPlacementType:
    OneLevelBasedHosted = "OneLevelBasedHosted"


class View:
    pass


class ViewSheet:
    pass


class FamilyInstance:
    pass
