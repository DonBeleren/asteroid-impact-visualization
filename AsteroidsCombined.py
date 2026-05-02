"""PyQt5 viewer with v02, tev, and prs layered together in one window."""

from PyQt5.QtWidgets import QApplication, QWidget, QMainWindow, QSlider, QGridLayout, QLabel, QPushButton, QTextEdit
import PyQt5.QtCore as QtCore
from PyQt5.QtCore import Qt
import vtk
from vtk.qt.QVTKRenderWindowInteractor import QVTKRenderWindowInteractor
import argparse
import sys

frame_counter = 0

def make_readerFilter(data, name):
    vti_reader = vtk.vtkXMLImageDataReader()
    vti_reader.SetFileName(data)
    vti_reader.Update()
    print(vti_reader.GetOutput().GetPointData())
    vti_reader.GetOutput().GetPointData().SetActiveScalars(name)
    return [vti_reader]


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
        self.slider_x = QSlider()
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
        self.gridlayout.addWidget(QLabel("X values Slider"), 4, 1, 1, 1)
        self.gridlayout.addWidget(self.slider_x, 4, 2, 1, 1)


        MainWindow.setCentralWidget(self.centralWidget)

class PyQtDemo(QMainWindow):

    def __init__(self, parent = None):
        QMainWindow.__init__(self, parent)
        self.ui = Ui_MainWindow()
        self.ui.setupUi(self)

        self.x = 0

        self.plane1 = vtk.vtkPlane()
        self.plane1.SetOrigin(self.x, 0, 0)

        [self.v02_data] = make_readerFilter(args.v02, 'v02')
        [self.tev_data] = make_readerFilter(args.tev, 'tev')
        [self.prs_data] = make_readerFilter(args.prs, 'prs')

        # prs
        self.colorFunction = vtk.vtkColorTransferFunction()
        self.colorFunction.SetColorSpaceToRGB()
        self.colorFunction.AddRGBPoint(0.0, 0.0, 0.0, 1.0)
        self.colorFunction.AddRGBPoint(33951.9, 1.0, 0.0, 0.0)
        self.colorFunction.AddRGBPoint(100000000, 0.0, 1.0, 0.0)
        self.colorFunction.AddRGBPoint(200000000, 0.0, 0.0, 1.0)
        self.colorFunction.AddRGBPoint(3430000000, 1.0, 1.0, 1.0)
        self.colorFunction.AddRGBPoint(3444750000, 0.0, 1.0, 0.0)
        self.colorFunction.AddRGBPoint(3450000000, 1.0, 1.0, 1.0)

        #prs
        self.opacityTransferFunction = vtk.vtkPiecewiseFunction()
        self.opacityTransferFunction.AddPoint(0, 0.0) #shouldnt exist
        self.opacityTransferFunction.AddPoint(33951.9, 0.001)
        self.opacityTransferFunction.AddPoint(1000000, 0.0)
        self.opacityTransferFunction.AddPoint(7000000, 0.0)
        self.opacityTransferFunction.AddPoint(100000000, 0.0)
        self.opacityTransferFunction.AddPoint(200000000, 0.0)
        self.opacityTransferFunction.AddPoint(300000000, 0.0)
        self.opacityTransferFunction.AddPoint(310000000, 0.0)
        self.opacityTransferFunction.AddPoint(320000000, 0.0)
        self.opacityTransferFunction.AddPoint(3444750000, 0.0)

        self.volumeProperty = vtk.vtkVolumeProperty()
        self.volumeProperty.SetColor(self.colorFunction)
        self.volumeProperty.SetScalarOpacity(self.opacityTransferFunction)
        self.volumeProperty.SetInterpolationTypeToLinear()

        self.volumeMapper = vtk.vtkGPUVolumeRayCastMapper()
        self.volumeMapper.SetBlendModeToComposite()
        self.volumeMapper.SetInputConnection(self.prs_data.GetOutputPort())
        self.volumeMapper.AutoAdjustSampleDistancesOff()
        self.volumeMapper.SetSampleDistance(10000)

        self.volume = vtk.vtkVolume()
        self.volume.SetMapper(self.volumeMapper)
        self.volume.SetProperty(self.volumeProperty)


        #this is the color bar
        scalarBar = vtk.vtkScalarBarActor()
        scalarBar.SetLookupTable(self.colorFunction)
        scalarBar.GetPositionCoordinate().SetCoordinateSystemToNormalizedViewport()
        scalarBar.GetPositionCoordinate().SetValue(0.1, .001)
        scalarBar.SetOrientationToHorizontal()
        scalarBar.SetWidth(0.8)
        scalarBar.SetHeight(0.1)

        # Create the Renderer
        self.ren = vtk.vtkRenderer()
        self.ren.AddVolume(self.volume)


        self.ren.AddActor2D(scalarBar)
        self.ren.GradientBackgroundOn()  # Set gradient for background
        self.ren.SetBackground(0.75, 0.75, 0.75)  # Set background to silver
        self.ren.ResetCamera()
        self.ren.GetActiveCamera().Azimuth(180)
        self.ren.GetActiveCamera().Roll(180)
        self.ui.vtkWidget.GetRenderWindow().AddRenderer(self.ren)
        self.iren = self.ui.vtkWidget.GetRenderWindow().GetInteractor()

        # Setting up widgets
        def slider_setup(slider, val, bounds, interv):
            slider.setOrientation(QtCore.Qt.Horizontal)
            slider.setValue(float(val))
            slider.setTracking(False)
            slider.setTickInterval(interv)
            slider.setTickPosition(QSlider.TicksAbove)
            slider.setRange(bounds[0], bounds[1])

        slider_setup(self.ui.slider_x, self.x, [0, 100], 10)

    def x_callback(self, val):
        self.x = val
        self.plane1.SetOrigin(self.x, 0, 0)
        self.ui.vtkWidget.GetRenderWindow().Render()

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
    parser.add_argument('tev')
    parser.add_argument('v02')
    parser.add_argument('data')
    parser.add_argument('head')

    args = parser.parse_args()


    app = QApplication(sys.argv)
    window = PyQtDemo()
    window.ui.vtkWidget.GetRenderWindow().SetSize(args.resolution[0], args.resolution[1])
    window.ui.log.insertPlainText('Set render window resolution to {}\n'.format(args.resolution))
    window.show()
    window.setWindowState(Qt.WindowMaximized)  # Maximize the window
    window.iren.Initialize() # Need this line to actually show
                             # the render inside Qt

    window.ui.slider_x.valueChanged.connect(window.x_callback)

    sys.exit(app.exec_())
