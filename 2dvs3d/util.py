import os
import math

# 3D 仿真输入统一放在 inputs_3d/，便于集中编辑
INPUTS_3D_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "inputs_3d")
os.makedirs(INPUTS_3D_DIR, exist_ok=True)


def _inputs_path(name):
    return os.path.join(INPUTS_3D_DIR, name)


# core_height = 0.008
# core_width = 0.006
n_core_x = 4
n_core_y = 3
n_layer=4

gsa_ratio = 0.111
mc_ratio = 0.18
tsv_ratio = 0.005
compute_ratio = 0.385/1.385

logic_file = _inputs_path("3d_logic.flp")
tsv_file = _inputs_path("3d_TSV.flp")
trace_file = _inputs_path("3d_architecture.ptrace")
tim_file = _inputs_path("3d_TIM.flp")


file_name = [
    _inputs_path(n)
    for n in [
        "3d_logic.flp",
        "3d_TSV.flp",
        "3d_dram_0.flp",
        "3d_dram_1.flp",
        "3d_dram_2.flp",
        "3d_dram_3.flp",
        "3d_TIM.flp",
        "3d_architecture.ptrace",
    ]
]
for file in file_name:
    if os.path.exists(file):
        os.remove(file)

def core_flp_gen(output_file, core_id, init_width, init_height, core_width, core_height, comm_area_ratio, compute_area_ratio):
    ##logic flp
    temp_height = init_height
    temp_width = init_width
    temp_height = round(temp_height,10)
    temp_width = round(temp_width,10)

    pe_area = core_width*core_height*compute_area_ratio
    pe_width = pe_height = round(math.sqrt(pe_area), 10)

    comm_width = round(core_width - pe_width, 10)
    comm_height = pe_height

    buffer_width = core_width
    buffer_height = round((core_height-pe_height)/2, 10)

    content = f"core_{core_id}_buffer_0 {buffer_width} {buffer_height} {temp_width} {temp_height}"
    with open(output_file, 'a') as file:
        file.write(content + '\n')
    temp_height += buffer_height
    temp_height = round(temp_height,10)

    content = f"core_{core_id}_pe {pe_width} {pe_height} {temp_width} {temp_height}"
    with open(output_file, 'a') as file:    
        file.write(content + '\n')
    temp_width += pe_width
    temp_width = round(temp_width,10)

    content = f"core_{core_id}_comm {comm_width} {comm_height} {temp_width} {temp_height}"
    with open(output_file, 'a') as file:
        file.write(content + '\n')
    temp_height += comm_height
    temp_height = round(temp_height,10)
    temp_width = init_width


    content = f"core_{core_id}_buffer_1 {buffer_width} {buffer_height} {temp_width} {temp_height}"
    with open(output_file, 'a') as file:
        file.write(content + '\n')
    temp_height += buffer_height
    temp_height = round(temp_height,10)

# def dram_flp_gen(outputfile, layer_id, core_id, init_width, init_height, core_width, core_height, gsa_area_ratio):

#     dram_array_width = core_width
#     dram_array_height = round(core_height * (1-gsa_area_ratio) /2 , 8)
#     dram_gsa_width = core_width
#     dram_gsa_height = round(core_height * gsa_area_ratio , 8)

#     width_tem = init_width
#     height_tem = init_height
    
#     content = f"core_{core_id}_dram_{layer_id}_array_0 {dram_array_width} {dram_array_height} {width_tem} {height_tem}"
#     with open(outputfile, 'a') as file:
#         file.write(content + '\n')
        
#     height_tem += dram_array_height
#     height_tem = round(height_tem, 8)

#     content = f"core_{core_id}_dram_{layer_id}_gsa {dram_gsa_width} {dram_gsa_height} {width_tem} {height_tem}"
#     with open(outputfile, 'a') as file:
#         file.write(content + '\n')

#     height_tem += dram_gsa_height
#     height_tem = round(height_tem, 8)

#     content = f"core_{core_id}_dram_{layer_id}_array_1 {dram_array_width} {dram_array_height} {width_tem} {height_tem}"
#     with open(outputfile, 'a') as file:
#         file.write(content + '\n')
def dram_flp_gen(outputfile, layer_id, core_id, init_width, init_height, core_width, core_height, gsa_area_ratio):

    content = f"core_{core_id}_dram_{layer_id} {core_width} {core_height} {init_width} {init_height}"
    with open(outputfile, 'a') as file:
        file.write(content + '\n')

def tsv_flp_gen(outputfile, core_id, init_width, init_height, core_width, core_height, tsv_ratio):

    width_tem = init_width
    height_tem = init_height

    tsv_width = core_width
    tsv_height = round(core_height*(1-tsv_ratio), 10)
    tsv_unit_width = core_width
    tsv_unit_height = round(core_height*tsv_ratio, 10)

    content = f"core_{core_id}_TSV0 {tsv_width} {tsv_height} {width_tem} {height_tem}"
    with open(outputfile, 'a') as file:
        file.write(content + '\n')

    height_tem += tsv_height
    height_tem = round(height_tem,10)

    content = f"core_{core_id}_TSV_unit {tsv_unit_width} {tsv_unit_height} {width_tem} {height_tem} 4e6 0.0058"
    with open(outputfile, 'a') as file:
        file.write(content + '\n')

    height_tem += tsv_unit_height
    height_tem = round(height_tem,10)



def flp_gen(n_layer, core_width, core_height, n_core_x, n_core_y, logic_file, tsv_file, tim_file, gsa_area_ratio, mc_area_ratio, tsv_area_ratio, compute_area_ratio):
    core_id = 0
    init_width = 0
    init_height = 0
    for i in range(n_core_y):
        for j in range(n_core_x):
            core_flp_gen(logic_file, core_id, init_width, init_height, core_width, core_height, mc_area_ratio, compute_area_ratio)
            # tsv_flp_gen(tsv_file, core_id, init_width, init_height, core_width, core_height, tsv_area_ratio)

            # for k in range (n_layer):
            #     dram_file = f"3d_dram_{k}.flp"
            #     dram_flp_gen(dram_file, k, core_id, init_width, init_height, core_width, core_height, gsa_area_ratio)

            core_id += 1
            init_width += core_width
            init_width = round(init_width, 8)

        init_width = 0
        init_height += core_height
        init_height =round(init_height, 8)

    ##TIM
    content = f"TIM {core_width*n_core_x} {core_height*n_core_y} 0 0"
    with open(tim_file, 'w') as file:
        file.write(content + '\n')

def ptrace_gen(n_layer,n_core_x,n_core_y,trace_file):
    content = f""
    core_id = 0
    for i in range(n_core_y):
        for j in range(n_core_x):
            content += f"core_{core_id}_pe core_{core_id}_buffer_0 core_{core_id}_buffer_1 core_{core_id}_comm "
            core_id += 1

    # for k in range(n_layer):
    #     core_id = 0
    #     for i in range(n_core_y):
    #         for j in range(n_core_x):    
    #             content += f"core_{core_id}_dram_{k}_array_0 core_{core_id}_dram_{k}_gsa core_{core_id}_dram_{k}_array_1  "
    #             core_id += 1
    # for k in range(n_layer):
    #     core_id = 0
    #     for i in range(n_core_y):
    #         for j in range(n_core_x):    
    #             content += f"core_{core_id}_dram_{k}  "
    #             core_id += 1

    with open(trace_file, 'w') as file:
        file.write(content + '\n')

def keyword_gen(n_layer,n_core_x,n_core_y, hotspot_only = False):
    keywords_logic = []
    keywords_dram = [[] for _ in range(n_layer)]
    middle_core_id = n_core_x * n_core_y // 2   
    for i in range(1+n_layer):
        core_id = 0
        for j in range(n_core_x):
            for k in range(n_core_y):

                if hotspot_only:
                    if core_id < middle_core_id-1 or core_id > middle_core_id :
                        core_id += 1
                        continue

                ## logic layer
                if i == 0:
                    keywords_logic.append(f"layer_{2*i}_core_{core_id}_mc")
                    keywords_logic.append(f"layer_{2*i}_core_{core_id}_pe")
                    keywords_logic.append(f"layer_{2*i}_core_{core_id}_buffer")
                
                ## dram layer
                else:
                    # keywords_dram[i-1].append(f"layer_{2*i}_core_{core_id}_dram_{i-1}_array_0")
                    # keywords_dram[i-1].append(f"layer_{2*i}_core_{core_id}_dram_{i-1}_gsa")
                    # keywords_dram[i-1].append(f"layer_{2*i}_core_{core_id}_dram_{i-1}_array_1")
                    keywords_dram[i-1].append(f"layer_{2*i}_core_{core_id}_dram_{i-1}")

                core_id += 1

    return keywords_logic, keywords_dram

def data2csv(input_file, data=None):
    # 如果没有传入data,则初始化一个空字典
    if data is None:
        data = {}

    # 检查输入文件是否存在
    if os.path.exists(input_file):
        with open(input_file, "r") as f:
            for line in f:
                key, value = line.split()
                # 如果key已存在,则在value后添加新值
                if key in data:
                    data[key] = data[key] + f",{value}"
                # 如果key不存在,则创建新的键值对
                else:
                    data[key] = value
    return data


def merge_data(data, title, keywords, infile):
    with open(infile, "a") as f:
        # 写入标题行
        f.write(",".join([""] + title) + "\n")
        for key in data:
            if key in keywords:
                values = data[key].lstrip()
                f.write(f"{key},{values}\n")




##ptrace
# content = f""
# core_id = 0
# for i in range(n_core_y):
#     for j in range(n_core_x):
#         content += f"core_{core_id}_pe_0 core_{core_id}_buffer_0 core_{core_id}_mc core_{core_id}_buffer_1 core_{core_id}_pe_1 "
#         for k in range(n_layer):
#             content += f"core_{core_id}_dram_{k}_array_0 core_{core_id}_dram_{k}_gsa core_{core_id}_dram_{k}_array_1  "
#         core_id += 1

# with open(trace_file, 'w') as file:
#     file.write(content + '\n')
