import os
import subprocess
import shutil



total_height = 0.008*2
total_width = 0.006*2


##logic flp
file_name = "3d_logic.flp"
if os.path.exists(file_name):
    os.remove(file_name)

mc_width = total_width
mc_height = round(total_height * 0.18,8)
compute_area_ratio = 0.385/(1+0.385)
reg_area_ratio = 0.6

pe_width = round(total_width*(1-reg_area_ratio)/16, 8)

pe_height = round((total_height-mc_height)*compute_area_ratio/2, 8)

reg_width = round(total_width*reg_area_ratio/16, 8)
reg_height = round((total_height-mc_height)*compute_area_ratio/2, 8)

buffer_width = total_width
buffer_height = round((total_height-mc_height) * (1-compute_area_ratio) / 2 , 8)

n_tile = 16
height_now = 0
width_now = 0

for i in range(n_tile):

    content = f"pe_{i} {pe_width} {pe_height} {width_now} {height_now}"
    with open(file_name, 'a') as file:
        file.write(content + '\n')
    width_now += pe_width
    width_now = round(width_now,8)

    content = f"reg_{i} {reg_width} {reg_height} {width_now} {height_now}"
    with open(file_name, 'a') as file:
        file.write(content + '\n')
    width_now += reg_width
    width_now = round(width_now,8)

width_now = 0
height_now += pe_height
height_now = round(height_now,8)

content = f"buffer_0 {buffer_width} {buffer_height} {width_now} {height_now}"
with open(file_name, 'a') as file:
    file.write(content + '\n')
height_now += buffer_height
height_now = round(height_now,8)

content = f"io_core {mc_width} {mc_height} {width_now} {height_now}"
with open(file_name, 'a') as file:
    file.write(content + '\n')
height_now += mc_height
height_now = round(height_now,8)

content = f"buffer_1 {buffer_width} {buffer_height} {width_now} {height_now}"
with open(file_name, 'a') as file:
    file.write(content + '\n')
height_now += buffer_height
height_now = round(height_now,8)

for i in range(n_tile):

    content = f"pe_{16+i} {pe_width} {pe_height} {width_now} {height_now}"
    with open(file_name, 'a') as file:
        file.write(content + '\n')
    width_now += pe_width
    width_now = round(width_now,8)
    content = f"reg_{16+i} {reg_width} {reg_height} {width_now} {height_now}"
    with open(file_name, 'a') as file:
        file.write(content + '\n')
    width_now += reg_width
    width_now = round(width_now,8)

# content=f""
# for i in range(16):
#     content += f"pe_{i+16} reg_{i+16} "
# print(content)

##dram flp
n_layer=4
gsa_ratio = 0.111


dram_array_width = total_width
dram_array_height = round(total_height * (1-gsa_ratio) /2 , 8)
dram_gsa_width = total_width
dram_gsa_height = round(total_height * gsa_ratio , 8)

for i in range(n_layer):
    width_now = 0
    height_now = 0
    file_name=f"3d_dram_{i}.flp"
    if os.path.exists(file_name):
        os.remove(file_name)
    
    content = f"dram_{i}_array_0 {dram_array_width} {dram_array_height} {width_now} {height_now}"
    with open(file_name, 'a') as file:
        file.write(content + '\n')
        
    height_now += dram_array_height
    height_now = round(height_now, 8)

    content = f"gsa_{i} {dram_gsa_width} {dram_gsa_height} {width_now} {height_now}"
    with open(file_name, 'a') as file:
        file.write(content + '\n')

    height_now += dram_gsa_height
    height_now = round(height_now, 8)

    content = f"dram_{i}_array_1 {dram_array_width} {dram_array_height} {width_now} {height_now}"
    with open(file_name, 'a') as file:
        file.write(content + '\n')


##tsv
file_name=f"3d_TSV.flp"
if os.path.exists(file_name):
    os.remove(file_name)
width_now = 0
height_now = 0
tsv_unit_ratio = 0.005

tsv_width = total_width
tsv_height = round(total_height*(1-tsv_unit_ratio)/2, 8)
tsv_unit_width = total_width
tsv_unit_height = round(total_height*tsv_unit_ratio, 8)

content = f"TSV0 {tsv_width} {tsv_height} {width_now} {height_now}"
with open(file_name, 'a') as file:
    file.write(content + '\n')

height_now += tsv_height
height_now = round(height_now,8)

content = f"TSV_unit {tsv_unit_width} {tsv_unit_height} {width_now} {height_now}"
with open(file_name, 'a') as file:
    file.write(content + '\n')

height_now += tsv_unit_height
height_now = round(height_now,8)

content = f"TSV1 {tsv_width} {tsv_height} {width_now} {height_now}"
with open(file_name, 'a') as file:
    file.write(content + '\n')

##TIM
file_name=f"3d_TIM.flp"
if os.path.exists(file_name):
    os.remove(file_name)
width_now = 0
height_now = 0

content = f"TIM {total_width} {total_height} {width_now} {height_now}"
with open(file_name, 'a') as file:
    file.write(content + '\n')