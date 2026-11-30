import glob
import os
import numpy as np

def findMeanShape(shapeModelDir):

    # shapeModelDir = 'C:/Users/Joe/Desktop/Perthes/FINAL final model/BASE_particles'

    if os.path.exists(shapeModelDir + '/meanshape_local.particles'):
        os.remove(shapeModelDir + '/meanshape_local.particles')
    
    fileList = sorted(glob.glob(shapeModelDir + '/*local.particles'))
    for i in range(len(fileList)):
        if i == 0:
            meanShape = np.loadtxt(fileList[i])
        else:
            meanShape += np.loadtxt(fileList[i])
    meanShape = meanShape / len(fileList)
    nmMS = shapeModelDir + '/meanshape_local.particles'
    np.savetxt(nmMS, meanShape)
