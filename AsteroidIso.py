"""PyQt5 viewer that draws an isosurface contour instead of volume rendering."""

from PyQt5.QtWidgets import QApplication, QWidget, QMainWindow, QSlider, QGridLayout, QLabel, QPushButton, QTextEdit
import PyQt5.QtCore as QtCore
from PyQt5.QtCore import Qt
import vtk
from vtk.qt.QVTKRenderWindowInteractor import QVTKRenderWindowInteractor
import argparse
import sys

frame_counter = 0

def make_readerFilter(data):
    vti_reader = vtk.vtkXMLImageDataReader()
    vti_reader.SetFileName(data)
    vti_reader.Update()
    return [vti_reader]


def read_param(path):
    param = []
    with open(path) as fileParam:
        for line in fileParam:
            if line[0] != '#':
                param.append([float(x) for x in line.split()])
    return [param]


def make_image():
    return [image_source]

def save_frame(window, log):
    global frame_counter
    global args
    file_name = args.output + str(frame_counter).zfill(5) + ".png"
    image = vtk.vtkWindowToImageFilter()
    image.SetInput(window)
    png_writer = vtk.vtkPNGWriter()
    png_writer.SetInputConnection(image.GetOutputPort())
    png_writer.SetFileName(file_name)
    window.Render()
    png_writer.Write()
    frame_counter += 1
    if args.verbose:
        print(file_name + " has been successfully exported")
    log.insertPlainText('Exported {}\n'.format(file_name))

def key_pressed_callback(obj, event):
    global args
    key = obj.GetKeySym()
    if key == "s":
        save_frame()
    elif key == "c":
        print_camera_settings()
    elif key == "q":
        if args.verbose:
            print("User requested exit.")
        sys.exit()

def print_camera_settings(camera, text_window, log):
    global renderer
    camera = renderer.GetActiveCamera()
    print("Camera settings:")
    print("  * position:        %s" % (camera.GetPosition(),))
    print("  * focal point:     %s" % (camera.GetFocalPoint(),))
    print("  * up vector:       %s" % (camera.GetViewUp(),))
    print("  * clipping range:  %s" % (camera.GetClippingRange(),))


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        MainWindow.setObjectName('The Main Window')
        MainWindow.setWindowTitle('Simple VTK + PyQt5 Example')
        # in Qt, windows are made of widgets.
        # centralWidget will contains all the other widgets
        self.centralWidget = QWidget(MainWindow)
        # we will organize the contents of our setCentralWidget
        # in a grid / table layout
        self.gridlayout = QGridLayout(self.centralWidget)
        # vtkWidget is a widget that encapsulates a vtkRenderWindow
        # and the associated vtkRenderWindowInteractor. We add
        # it to centralWidget.
        # Here is a screenshot of the layout:
        # https://www.cs.purdue.edu/~cs530/projects/img/PyQtGridLayout.png
        self.vtkWidget = QVTKRenderWindowInteractor(self.centralWidget)
        # Sliders

        # Push buttons
        self.push_screenshot = QPushButton()
        self.push_screenshot.setText('Save screenshot')

        # Text windows


        self.log = QTextEdit()
        self.log.setReadOnly(True)
        # We are now going to position our widgets inside our
        # grid layout. The top left corner is (0,0)
        # Here we specify that our vtkWidget is anchored to the top
        # left corner and spans 3 rows and 4 columns.
        self.gridlayout.addWidget(self.vtkWidget, 0, 0, 4, 4)


        MainWindow.setCentralWidget(self.centralWidget)

class PyQtDemo(QMainWindow):

    def __init__(self, parent = None):
        QMainWindow.__init__(self, parent)
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.x = 0
        self.y = 0
        self.z = 0

        [self.FULL_data] = make_readerFilter(args.data)
        [self.v02_data] = make_readerFilter(args.v02)
        [self.prs_data] = make_readerFilter(args.prs)

        self.colorFunction = vtk.vtkColorTransferFunction()
        self.colorFunction.SetColorSpaceToRGB()
        self.colorFunction.AddRGBPoint(500, .6, 0, 0)
        self.colorFunction.AddRGBPoint(1000, 1, 0, 0)
        self.colorFunction.AddRGBPoint(1175, .7, .7, .7)

        isoValue = [500, 1020, 1175]
        opacity = [0.8, .04, 1]
        self.contourFilter = vtk.vtkContourFilter()
        self.contourFilter.SetInputConnection(self.FULL_data.GetOutputPort())
        self.contourFilter.SetValue(0, isoValue[0])

        self.clipMapper = vtk.vtkPolyDataMapper()
        self.clipMapper.SetInputConnection(self.contourFilter.GetOutputPort())
        self.clipMapper.SetLookupTable(self.colorFunction)
        self.clipMapper.ScalarVisibilityOn()

        self.completeActor = vtk.vtkActor()
        self.completeActor.GetProperty().SetOpacity(opacity[0])
        self.completeActor.SetMapper(self.clipMapper)

        scalarBar = vtk.vtkScalarBarActor()
        scalarBar.SetLookupTable(self.clipMapper.GetLookupTable())
        scalarBar.GetPositionCoordinate().SetCoordinateSystemToNormalizedViewport()
        scalarBar.GetPositionCoordinate().SetValue(0.3, .001)
        scalarBar.SetOrientationToHorizontal()
        scalarBar.SetWidth(0.4)
        scalarBar.SetHeight(0.1)

        self.ren = vtk.vtkRenderer()
        self.ren.AddActor(self.completeActor)

        self.ren.AddActor2D(scalarBar)
        self.ren.GradientBackgroundOn()
        self.ren.SetBackground(0.75, 0.75, 0.75)
        self.ren.ResetCamera()
        self.ren.GetActiveCamera().Azimuth(90)
        self.ren.GetActiveCamera().Roll(90)
        self.ui.vtkWidget.GetRenderWindow().AddRenderer(self.ren)
        self.iren = self.ui.vtkWidget.GetRenderWindow().GetInteractor()


    def screenshot_callback(self):
        save_frame(self.ui.vtkWidget.GetRenderWindow(), self.ui.log)

    def camera_callback(self):
        print_camera_settings(self.ren.GetActiveCamera(), self.ui.camera_info, self.ui.log)

    def quit_callback(self):
        sys.exit()

if __name__=="__main__":
    global args

    parser = argparse.ArgumentParser(
        description='Illustrate the use of PyQt5 with VTK')
    parser.add_argument('-r', '--resolution', type=int, metavar='int', nargs=2, help='Image resolution', default=[1024, 768])
    parser.add_argument('-o', '--output', type=str, metavar='filename', help='Base name for screenshots', default='frame_')
    parser.add_argument('-v', '--verbose', action='store_true', help='Toggle on verbose output')
    parser.add_argument('prs')
    parser.add_argument('v02')
    parser.add_argument('data')

    args = parser.parse_args()


    app = QApplication(sys.argv)
    window = PyQtDemo()
    window.ui.vtkWidget.GetRenderWindow().SetSize(args.resolution[0], args.resolution[1])
    window.ui.log.insertPlainText('Set render window resolution to {}\n'.format(args.resolution))
    window.show()
    window.setWindowState(Qt.WindowMaximized)  # Maximize the window
    window.iren.Initialize() # Need this line to actually show
                             # the render inside Qt


    sys.exit(app.exec_())
