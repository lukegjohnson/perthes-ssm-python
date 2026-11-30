import os
import glob
import math
import shutil
import subprocess
import numpy as np
import shapeworks as sw
import json
from findMeanShape import findMeanShape

# DEVELOPED USING SHAPEWORKS v6.3.0
# NEWER VERSIONS WILL WORK BUT RESULTS MAY DIFFER SLIGHTLY
   
print("\nStep 1. Load data and sort into batches")
"""
Step 1: ACQUIRE AND SORT DATA

"""
dataset_name = "two_stage_incremental_perthes"
output_directory = "Output/two_stage_incremental_perthes"
if not os.path.exists(output_directory):
    os.makedirs(output_directory)
    
# Read JSON parameters
with open("two_stage_incremental_perthes_params.json") as json_file:
    json_data = json.load(json_file)
    #print(json_data)

base_shape_ids = json_data["base_shapes"]
base_optimize_params = json_data["base_optimize_params"]
extend_optimize_params = json_data["extend_optimize_params"]
    
mesh_files = sorted(glob.glob("Data/*.stl"))
constraint_files = sorted(glob.glob("Data/*.json"))

# select base filenames from list
base_mesh_files = [file_name for file_name in mesh_files
    for shape_id in base_shape_ids if shape_id in file_name]
base_constraint_files = [file_name for file_name in constraint_files
    for shape_id in base_shape_ids if shape_id in file_name]

extend_mesh_files = [file_name for file_name in mesh_files if
    file_name not in base_mesh_files]
extend_constraint_files = [file_name for file_name in constraint_files if
    file_name not in base_constraint_files]


project_location = output_directory + "/"
if not os.path.exists(project_location):
    os.makedirs(project_location)

shape_model_dir = project_location + 'BASE_particles/'

number_domains = 1

"""
Step 2: Base optimization
Next we create a base shape model by optimizing on the first batch
For more details on the plethora of parameters for shapeworks please refer 
to: http://sciinstitute.github.io/ShapeWorks/workflow/optimize.html
"""
print("\nStep 2: Optimize particles on initial shapes.")
# Create project spreadsheet

# Clear particle directory if it already exists
if os.path.exists(shape_model_dir):
    particle_files = glob.glob(shape_model_dir + '*')    
    for f in particle_files:
        os.remove(f)    
    # shutil.rmtree fails on Windows Onedrive folders because python 
    # doesn't have permission to delete directories there. 
    #shutil.rmtree(shape_model_dir)
# Set subjects
subjects = []

for i in range(len(base_mesh_files)):
    subject = sw.Subject()
    subject.set_number_of_domains(number_domains)
    rel_mesh_file = sw.utils.get_relative_paths(
        [os.getcwd() + "/" + base_mesh_files[i]], project_location)
    subject.set_original_filenames(rel_mesh_file)
    subject.set_groomed_filenames(rel_mesh_file)
    rel_constraint_files = sw.utils.get_relative_paths(
        [os.getcwd() + '/' + base_constraint_files[i]], project_location
        )
    subject.set_constraints_filenames(rel_constraint_files)
    subjects.append(subject)
# Set project
project = sw.Project()
project.set_subjects(subjects)
parameters = sw.Parameters()

# Add param dictionary to spreadsheet
for key in base_optimize_params:
    parameters.set(key, sw.Variant([base_optimize_params[key]]))
project.set_parameters("optimize", parameters)
spreadsheet_file = output_directory + "/BASE.xlsx"
project.save(spreadsheet_file)

# Run optimization
optimize_cmd = ('shapeworks optimize --progress --name ' \
    + spreadsheet_file).split()
print(optimize_cmd)
subprocess.check_call(optimize_cmd)

# Analyze initial model
print(["\nOpening studio to display initial model. " 
"\nClose studio to continue running the use case.\n"])
analyze_cmd = ('ShapeWorksStudio ' + spreadsheet_file).split()
subprocess.check_call(analyze_cmd)


# Step 3: Incrementally optimize 
# Next we incrementally add meshes in optimization using the previous 
# shape model to initialize particles. The mean particles are used as 
# initalization for new shapes.
print("\nStep 3: Incremental optimization")

# Run optimization on complete dataset
# Update meanshape
findMeanShape(shape_model_dir)
mean_shape_path = shape_model_dir + '/meanshape_local.particles'
# Set subjects
subjects = []
# Add current shape model (e.g. all previous batches)
for j in range(len(base_mesh_files)):
    subject = sw.Subject()
    subject.set_number_of_domains(number_domains)
    rel_mesh_file = sw.utils.get_relative_paths(
        [os.getcwd() + "/" + base_mesh_files[j]], project_location)
    subject.set_original_filenames(rel_mesh_file)
    subject.set_groomed_filenames(rel_mesh_file)
    particle_file = shape_model_dir + \
        os.path.basename(rel_mesh_file[0]).replace(
            ".stl", "_local.particles")
    rel_particle_file = sw.utils.get_relative_paths(
        [os.getcwd() + "/" + particle_file],  project_location)
    subject.set_landmarks_filenames(rel_particle_file)
    rel_constraint_files = sw.utils.get_relative_paths(
        [os.getcwd() + '/' + base_constraint_files[j]], project_location)
    subject.set_constraints_filenames(rel_constraint_files)
    subjects.append(subject)
# Add new shapes in current batch - intialize with meanshape
for k in range(len(extend_mesh_files)):
    subject = sw.Subject()
    subject.set_number_of_domains(number_domains)
    rel_mesh_file = sw.utils.get_relative_paths(
        [os.getcwd() + "/" + extend_mesh_files[k]], project_location)
    subject.set_original_filenames(rel_mesh_file)
    subject.set_groomed_filenames(rel_mesh_file)
    rel_particle_file = sw.utils.get_relative_paths(
        [os.getcwd() + "/" + mean_shape_path],  project_location)
    subject.set_landmarks_filenames(rel_particle_file)
    rel_constraint_files = sw.utils.get_relative_paths(
        [os.getcwd() + '/' + extend_constraint_files[k]], project_location)
    subject.set_constraints_filenames(rel_constraint_files)
    subjects.append(subject)
# Set project
project = sw.Project()
project.set_subjects(subjects)
parameters = sw.Parameters()

# Update parameters for incremental optimization
for key in extend_optimize_params:
    parameters.set(key, sw.Variant([extend_optimize_params[key]]))
project.set_parameters("optimize", parameters)
spreadsheet_file = output_directory + "/EXTEND.xlsx"
project.save(spreadsheet_file)

# Run optimization
optimize_cmd = ('shapeworks optimize --progress --name ' +
                spreadsheet_file).split()
subprocess.check_call(optimize_cmd)


"""
Step 4: ANALYZE - open in studio
For more information about the analysis step, see:
# http://sciinstitute.github.io/ShapeWorks/workflow/analyze.html
"""
print("\nStep 4. Analysis - Launch ShapeWorksStudio")
analyze_cmd = ('ShapeWorksStudio ' + spreadsheet_file).split()
subprocess.check_call(analyze_cmd)

