import os
import math
import random
import csv
# core_height = 0.008
# core_width = 0.006
n_core_x = 4
n_core_y = 3
n_layer=4

gsa_ratio = 0.111
mc_ratio = 0.18
tsv_ratio = 0.005   
compute_ratio = 0.385/1.385

logic_file = "3d_logic.flp"
tsv_file = "3d_TSV.flp"
trace_file=f"3d_architecture.ptrace"
tim_file=f"3d_TIM.flp"



file_name = ["3d_logic.flp","3d_TSV.flp","3d_dram_0.flp","3d_dram_1.flp","3d_dram_2.flp","3d_dram_3.flp","3d_TIM.flp","3d_architecture.ptrace"]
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



def flp_gen(n_layer, core_width, core_height, n_core_x, n_core_y, output_dir, logic_file, tsv_file, tim_file, gsa_area_ratio, mc_area_ratio, tsv_area_ratio, compute_area_ratio):
    core_id = 0
    init_width = 0
    init_height = 0
    for i in range(n_core_y):
        for j in range(n_core_x):
            core_flp_gen(f"{output_dir}/{logic_file}", core_id, init_width, init_height, core_width, core_height, mc_area_ratio, compute_area_ratio)
            tsv_flp_gen(f"{output_dir}/{tsv_file}", core_id, init_width, init_height, core_width, core_height, tsv_area_ratio)

            for k in range (n_layer):
                dram_file = f"{output_dir}/3d_dram_{k}.flp"
                dram_flp_gen(dram_file, k, core_id, init_width, init_height, core_width, core_height, gsa_area_ratio)

            core_id += 1
            init_width += core_width
            init_width = round(init_width, 8)

        init_width = 0
        init_height += core_height
        init_height =round(init_height, 8)

    ##TIM
    content = f"TIM {core_width*n_core_x} {core_height*n_core_y} 0 0"
    with open(f"{output_dir}/{tim_file}", 'w') as file:
        file.write(content + '\n')

def ptrace_gen(output_dir, n_layer,n_core_x,n_core_y,trace_file):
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
    for k in range(n_layer):
        core_id = 0
        for i in range(n_core_y):
            for j in range(n_core_x):    
                content += f"core_{core_id}_dram_{k}  "
                core_id += 1

    with open(f"{output_dir}/{trace_file}", 'w') as file:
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
                    keywords_logic.append(f"layer_{2*i}_core_{core_id}_buffer_0")
                    keywords_logic.append(f"layer_{2*i}_core_{core_id}_buffer_1")
                ## dram layer
                # else:
                #     # keywords_dram[i-1].append(f"layer_{2*i}_core_{core_id}_dram_{i-1}_array_0")
                #     # keywords_dram[i-1].append(f"layer_{2*i}_core_{core_id}_dram_{i-1}_gsa")
                #     # keywords_dram[i-1].append(f"layer_{2*i}_core_{core_id}_dram_{i-1}_array_1")
                #     keywords_dram[i-1].append(f"layer_{2*i}_core_{core_id}_dram_{i-1}")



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


def layout_gen(core_ratio, n_core_x, n_core_y):
    n_core = n_core_x * n_core_y
    n_cluster = n_core // (core_ratio+1)
    attention_core = []

    if core_ratio == 5:
        cluster_x=3
        cluster_y=2
    elif core_ratio == 3:
        cluster_x=2
        cluster_y=2
    elif core_ratio == 2:
        cluster_x=3
        cluster_y=2

    n_cluster_x = n_core_x // cluster_x
    n_cluster_y = n_core_y // cluster_y

    for i in range(n_cluster_y):

        core_id = i * n_core_x * cluster_y
        random.seed()
        for j in range(n_cluster_x):
            if core_ratio == 2:
                # 1
                rand = random.randint(0,2)
                attention_core_id = core_id + (rand>=1) * n_core_x + (rand==2)
                attention_core.append(attention_core_id)

                # 2
                rand = random.randint(0,2)
                attention_core_id = 1 + core_id + (rand>=1) + (rand==2) * n_core_x
                attention_core.append(attention_core_id)

            else:
                random_x = random.randint(0,cluster_x-1)
                random_y = random.randint(0,cluster_y-1)
                attention_core_id = core_id + random_x +  n_core_x * random_y
                attention_core.append(attention_core_id)

            core_id += cluster_x


    return attention_core

def n_cool_layout_gen(core_ratio, n_core_x, n_core_y):
    n_core = n_core_x * n_core_y
    n_cool_core = n_core // (core_ratio+1)
    n_central = n_core_y
    if core_ratio == 5:
        total = math.comb(8+n_central, 4)
    elif core_ratio == 3:
        total = math.comb(8+n_central, 4)
    return total

def util(core_ratio, util):
    attention_power_rato = 12/64
    compute_util = util/(((core_ratio*1 + attention_power_rato))/(1+core_ratio))
    return compute_util


def cool_layout_gen(core_ratio, n_core_x, n_core_y):

    random.seed()
    if core_ratio == 5:
        attention_core = [20,21,26,27]
        if n_core_y == 10:
            attention_core = [20,26,27,32,33,38]
        if n_core_y == 12:
            attention_core = [26,27,32,33,38,39,44,45]
    elif core_ratio == 3:
        attention_core = [14,15,20,21,26,27,32,33]
        if n_core_y == 10:
            attention_core = [14,15,20,21,26,27,32,33,38,39,44,45]
        if n_core_y == 12:
            attention_core = [20,21,26,27,32,33,38,39,44,45,50,51]

    if core_ratio == 5:
        if n_core_y == 8:
            core_list = [13, 14, 15, 16, 19, 22, 25, 28, 31, 32, 33, 34]
        elif n_core_y == 10:
            core_list = [13, 14, 15, 19, 21, 22, 25, 28, 31, 33, 37, 39,40, 43, 44, 45]
        elif n_core_y == 12:
            core_list = [19, 20, 21, 22, 25, 28, 31, 34, 37, 40, 43, 46, 49, 50, 51, 52]        
        random_choice = random.sample(core_list, k=4)

    if core_ratio == 3:
        if n_core_y == 8:
            core_list = [7, 8, 9, 10, 13, 16, 19, 22, 25, 28, 31, 34, 37, 38, 39, 40]
            random_choice = random.sample(core_list, k=4)
        elif n_core_y == 10:
            core_list = [7, 8, 9, 13, 14, 15, 16, 19, 22, 25, 28, 31, 34, 37, 40, 43, 45, 46, 49, 50, 51]
            random_choice = random.sample(core_list, k=5)
        elif n_core_y == 12:
            core_list =[13, 14, 15, 16, 19, 22, 25, 28, 31, 34, 37, 40, 43, 46, 49, 52, 55, 56, 57, 58]           
            random_choice = random.sample(core_list, k=6)

    for i in random_choice:
        attention_core.append(i)

    return attention_core

def layout_gen(core_ratio, n_core_x, n_core_y):
    n_core = n_core_x * n_core_y
    n_cluster = n_core // (core_ratio+1)
    attention_core = []

    if core_ratio == 5:
        cluster_x=3
        cluster_y=2
    elif core_ratio == 3:
        cluster_x=2
        cluster_y=2
    elif core_ratio == 2:
        cluster_x=3
        cluster_y=2

    n_cluster_x = n_core_x // cluster_x
    n_cluster_y = n_core_y // cluster_y

    for i in range(n_cluster_y):

        core_id = i * n_core_x * cluster_y
        random.seed()
        for j in range(n_cluster_x):
            if core_ratio == 2:
                # 1
                rand = random.randint(0,2)
                attention_core_id = core_id + (rand>=1) * n_core_x + (rand==2)
                attention_core.append(attention_core_id)

                # 2
                rand = random.randint(0,2)
                attention_core_id = 1 + core_id + (rand>=1) + (rand==2) * n_core_x
                attention_core.append(attention_core_id)

            else:
                random_x = random.randint(0,cluster_x-1)
                random_y = random.randint(0,cluster_y-1)
                attention_core_id = core_id + random_x +  n_core_x * random_y
                attention_core.append(attention_core_id)

            core_id += cluster_x


    return attention_core

def find_max_tem(file_path):
    max_value = float('-inf')
    try:
        with open(file_path, 'r') as file:
            for line in file:
                parts = line.strip().split()
                if len(parts) >= 2:
                    try:
                        value = float(parts[1])
                        max_value = max(max_value, value)
                    except ValueError:
                        continue
        return max_value if max_value != float('-inf') else None
    except FileNotFoundError:
        print(f"文件 {file_path} 不存在")
        return None

def save_temperature_to_csv(output_file, n_sample, n_core, core_ratio, compute_util, max_tem, performance):
    try:
        # 如果文件不存在,创建文件并写入表头
        if not os.path.exists(output_file):
            with open(output_file, 'w', newline='') as csvfile:
                writer = csv.writer(csvfile)
                writer.writerow(['n_sample', 'n_core', 'core_ratio', 'compute_util', 'Max Temperature', 'Performance'])
        
        # 追加写入数据
        with open(output_file, 'a', newline='') as csvfile:
            writer = csv.writer(csvfile)
            writer.writerow([n_sample, n_core, core_ratio, compute_util, max_tem, performance])
        print(f"数据已成功保存到 {output_file}")
    except Exception as e:
        print(f"保存CSV文件时出错: {str(e)}")

        

def modify_lcf_paths(lcf_file, output_dir):
    # 读取原始文件
    with open(lcf_file, 'r') as f:
        content = f.read()
    
    # 获取所有flp和ptrace文件名
    file_types = ['.flp']
    for file_type in file_types:
        lines = content.split('\n')
        for i, line in enumerate(lines):
            if file_type in line and not line.startswith('#'):
                filename = line.strip()
                new_path = os.path.join(output_dir, filename)
                lines[i] = new_path
        content = '\n'.join(lines)
    
    # 在output_dir中创建新的lcf文件
    output_lcf = os.path.join(output_dir, os.path.basename(lcf_file))
    with open(output_lcf, 'w') as f:
        f.write(content)
    
    return output_lcf  # 返回新文件的路径
    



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
