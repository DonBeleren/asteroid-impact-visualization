import os
import argparse
from os import walk

import vtk

DataStructure = {
    "Asteroid": {
        "Id": "v03",
        "sampleDistance": 0.15,
        "amb": 0.2,
        "spe": 0.7,
        "dif": 0.6,
        "colors": {
            0.0: [1, 0.95, 0.95],
            0.15: [0.6, 0.5, 0.55],
            0.5: [0.4, 0.3, 0.4],
            1.0: [0.12, 0.12, 0.12]
        },
        "scalarOpacity": {
            0: 0,
            0.2: 0,
            1: 1,
            0.5: 0.5
        },
        "gradientOpacity": {
            0: 0.001,
            0.2: 0.05,
            0.5: 0.5,
            1: 1
        }
    },
    "Water": {
        "Id": "v02",
        "sampleDistance": 100,
        "amb": 0.3,
        "spe": 0.8,
        "dif": 0.6,
        "colors": {
            0: [0.0078, 0.7383, .80859],
            1: [0, 0, 1]
        },
        "scalarOpacity": {
            0: 0,
            0.2: 0.4,
            0.5: 0.6,
            0.8: .2,
            1: .2
        },
        "gradientOpacity": {
            0: 0.001,
            0.2: 0.05,
            0.5: 0.1,
            0.7: 0.2,
            1: 1
        }
    },
    "Temperature": {
        "Id": "tev",
        "sampleDistance": 0.15,
        "amb": 0.5,
        "spe": 0.8,
        "dif": 0.75,
        "colors": {
            0.0: [1, 1, 1],
            0.25: [1, 0.6,  .2],
            0.5: [1, 0, 0],
            1.0: [.5, 0, 0]
        },
        "scalarOpacity": {
            0.0: 0.0,
            0.25: .35,
            0.5: 0.55,
            1.0: 1.0
        },
        "gradientOpacity": {
            0: 0,
            0.5: 0.4,
            0.25: 0.05,
            1: 1
        }
    }
}


class VolumeRendering():
    count = 0

    def __init__(self, direc="./Data", output="."):
        self.output = output
        self.direc = direc
        self.volumesCombined()

    def readFileNames(self):
        fileNames = []
        mypath = self.direc
        for (dirpath, dirnames, filenames) in walk(mypath):
            fileNames.extend(filenames)
        return fileNames

    def colorMap(self, colors):
        volumeColor = vtk.vtkColorTransferFunction()
        for j, k in colors.items():
            volumeColor.AddRGBPoint(j, k[0], k[1], k[2])
        volumeColor.Build()
        return volumeColor

    def volumesCombined(self):
        fileNames = self.readFileNames()

        rangeFunction = range(len(fileNames))
        for i in rangeFunction:
            self.ren = vtk.vtkRenderer()
            self.ren.GradientBackgroundOn()
            self.ren.SetBackground(0, .19, .4)
            self.ren.ResetCamera()

            renWin = vtk.vtkRenderWindow()
            renWin.SetFullScreen(1)
            renWin.AddRenderer(self.ren)

            iren = vtk.vtkRenderWindowInteractor()

            reader = vtk.vtkXMLImageDataReader()
            reader.SetFileName(os.path.join(self.direc, fileNames[i]))
            reader.Update()
            data = reader.GetOutput()


            for i, j in DataStructure.items():
                scalars = vtk.vtkStructuredPoints()
                scalars.CopyStructure(data)
                scalars.GetPointData().SetScalars(data.GetPointData().GetArray(j["Id"]))

                volumeMapper = vtk.vtkSmartVolumeMapper()
                volumeMapper.SetInputData(scalars)
                volumeMapper.SetBlendModeToComposite()
                volumeMapper.InteractiveAdjustSampleDistancesOff()
                volumeMapper.SetSampleDistance(j["sampleDistance"])

                volumeColor = self.colorMap(j["colors"])

                volumeProperty = vtk.vtkVolumeProperty()
                volumeProperty.SetColor(volumeColor)

                volumeScalarOpacity = vtk.vtkPiecewiseFunction()
                for k, v in j["scalarOpacity"].items():
                    volumeScalarOpacity.AddPoint(k, v)
                volumeProperty.SetScalarOpacity(volumeScalarOpacity)

                volumeGradientOpacity = vtk.vtkPiecewiseFunction()
                for k, v in j["gradientOpacity"].items():
                    volumeGradientOpacity.AddPoint(k, v)
                volumeProperty.SetGradientOpacity(volumeGradientOpacity)

                volumeProperty.SetInterpolationTypeToLinear()
                volumeProperty.SetAmbient(j["amb"])
                volumeProperty.SetSpecular(j["spe"])
                volumeProperty.SetDiffuse(j["dif"])

                volume = vtk.vtkVolume()
                volume.SetMapper(volumeMapper)
                volume.SetProperty(volumeProperty)

                self.ren.AddViewProp(volume)

            iren.SetRenderWindow(renWin)
            iren.Initialize()

            self.ren.ResetCamera()
            self.ren.GetActiveCamera().Zoom(1.2)
            self.ren.GetActiveCamera().Azimuth(180)

            self.ren.ResetCameraClippingRange()

            scalarBar1 = vtk.vtkScalarBarActor()
            scalarBar1.SetOrientationToVertical()
            scalarBar1.SetLookupTable(self.colorMap(DataStructure["Water"]["colors"]))
            scalarBar1.SetTitle("Water")

            self.scalarBarW1 = vtk.vtkScalarBarWidget()
            self.scalarBarW1.SetInteractor(iren)
            self.scalarBarW1.SetScalarBarActor(scalarBar1)
            self.scalarBarW1.On()

            scalarBarRep = self.scalarBarW1.GetRepresentation()
            scalarBarRep.GetScalarBarActor().GetLabelTextProperty().SetFontFamilyToTimes()
            scalarBarRep.GetScalarBarActor().GetLabelTextProperty().SetFontSize(12)
            scalarBarRep.GetPositionCoordinate().SetValue(0.05, 0.1 + .2)
            scalarBarRep.GetScalarBarActor().SetMaximumHeightInPixels(200)
            scalarBarRep.GetScalarBarActor().SetMaximumWidthInPixels(50)

            scalarBar2 = vtk.vtkScalarBarActor()
            scalarBar2.SetOrientationToVertical()
            scalarBar2.SetLookupTable(self.colorMap(DataStructure["Temperature"]["colors"]))
            scalarBar2.SetTitle("Temperature")

            self.scalarBarW2 = vtk.vtkScalarBarWidget()
            self.scalarBarW2.SetInteractor(iren)
            self.scalarBarW2.SetScalarBarActor(scalarBar2)
            self.scalarBarW2.On()

            scalarBarRep = self.scalarBarW2.GetRepresentation()
            scalarBarRep.GetScalarBarActor().GetLabelTextProperty().SetFontFamilyToTimes()
            scalarBarRep.GetScalarBarActor().GetLabelTextProperty().SetFontSize(24)
            scalarBarRep.GetPositionCoordinate().SetValue(0.87, 0.4 )
            scalarBarRep.GetScalarBarActor().SetMaximumHeightInPixels(300)
            scalarBarRep.GetScalarBarActor().SetMaximumWidthInPixels(100)

            scalarBar = vtk.vtkScalarBarActor()
            scalarBar.SetOrientationToVertical()
            scalarBar.SetLookupTable(self.colorMap(DataStructure["Asteroid"]["colors"]))
            scalarBar.SetTitle("Asteroid")

            self.scalarBarW3 = vtk.vtkScalarBarWidget()
            self.scalarBarW3.SetInteractor(iren)
            self.scalarBarW3.SetScalarBarActor(scalarBar)
            self.scalarBarW3.On()

            scalarBarRep = self.scalarBarW3.GetRepresentation()
            scalarBarRep.GetScalarBarActor().GetLabelTextProperty().SetFontFamilyToTimes()
            scalarBarRep.GetScalarBarActor().GetLabelTextProperty().SetFontSize(12)
            scalarBarRep.GetPositionCoordinate().SetValue(.05, .1 + .6)
            scalarBarRep.GetScalarBarActor().SetMaximumHeightInPixels(200)
            scalarBarRep.GetScalarBarActor().SetMaximumWidthInPixels(50)

            file_name = self.count
            self.count += 1
            image = vtk.vtkWindowToImageFilter()
            image.SetInput(renWin)
            png_writer = vtk.vtkPNGWriter()
            png_writer.SetInputConnection(image.GetOutputPort())
            png_writer.SetFileName(os.path.join(self.output, str(file_name) + ".png"))
            png_writer.Write()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Render every VTI timestep in a folder to a PNG frame.")
    parser.add_argument("data", help="Folder of VTI timesteps")
    parser.add_argument("-o", "--output", default=".", help="Where to write PNG frames")
    args = parser.parse_args()
    os.makedirs(args.output, exist_ok=True)
    window = VolumeRendering(direc=args.data, output=args.output)