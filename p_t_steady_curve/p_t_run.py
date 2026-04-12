import os
import subprocess
import shutil

# 定义常量和变量
HOTSPOT_DIR = "/home/syhe/sim/HotSpot"
# total power

compute_peak_power = 5.94*4*2  #16TFLOPS
buffer_peak_power = 5.07*4  #2TB/S
dram_peak_power = 7.21*4 / 2 #512GB/S
# compute/sram power ratio
#compute2buffer_ratio = 0.6

# micro 2017 fine-grained dram
# dram internal power: row activation: data from row buffer to GSA : data from GSA to IO = 909/1024 : 1.51 ：1.71 = 0.89：1.51：1.17 (SeDRAM ignores GSA to IO)
example_e_act = 0.89
example_e_gsa = 1.51
example_e_io = 0
example_e_sum = example_e_act + example_e_gsa + example_e_io

dram_array_ratio = example_e_act / example_e_sum
GSA_ratio = example_e_gsa / example_e_sum
IO_ratio = example_e_io / example_e_sum

e_reg = 0.135*3
e_pe = 0.32
reg_ratio = e_reg*(e_reg+e_pe)
pe_ratio = e_pe*(e_reg+e_pe)


# logic/dram power ratio
#compute_util = [1, 0.6, 0.2]
compute_util = [1]
#buffer_util = [1, 0.6, 0.2]
buffer_util = [1]
#dram_util = [1, 0.6, 0.2]
dram_util = [1]
#logic2dram_ratio = [0.9,0.7]
# DRAM power ratio
# 0:  1:0:0:0    1:  0:1:0:0    2:  0:0:1:0   3:  0:0:0:1    4:  1:1:1:1
dram_layer = [0]
#dram_ratio = [0,1]
data = {}

# 删除并创建输出目录

outputs_dir = "outputs_util_3_6"
if os.path.exists(outputs_dir):
    shutil.rmtree(outputs_dir)
os.makedirs(outputs_dir)

final_output_file = os.path.join(outputs_dir, "final_output.csv")
with open(final_output_file, "w") as f:
    f.write("")

# keywords = [
#     "layer_0_compute_0", "layer_0_buffer_0", "layer_0_io_core",
#     "layer_0_compute_1", "layer_0_buffer_1", "layer_2_dram_0_array_0",
#     "layer_2_gsa_0", "layer_2_dram_0_array_1", "layer_4_dram_1_array_0",
#     "layer_4_gsa_1", "layer_4_dram_1_array_1", "layer_6_dram_2_array_0",
#     "layer_6_gsa_2", "layer_6_dram_2_array_1", "layer_8_dram_3_array_0",
#     "layer_8_gsa_3", "layer_8_dram_3_array_1"
# ]
# title = []

# 嵌套循环处理不同的逻辑和 DRAM 比例组合
for i in compute_util:
    for j in buffer_util:
        for k in dram_util:
            for m in dram_layer:
                print("------------------------------------------------------------------------------------------")
                print(f"-----------start compute_util_{i}_buffer_util{j}_dram_util_{k}_layer_{m}-----------------")
                print("------------------------------------------------------------------------------------------")

                # 创建子目录
                sub_outputs_dir = os.path.join(outputs_dir, f"compute_{i}_buffer_{j}_dram_{k}_layer_{m}")
                os.makedirs(sub_outputs_dir, exist_ok=True)

                # 复制并修改权限
                ptrace_src = "3d_architecture.ptrace"
                ptrace_dest = os.path.join(sub_outputs_dir, "power.ptrace")
                shutil.copyfile(ptrace_src, ptrace_dest)
                os.chmod(ptrace_dest, 0o777)

                # 计算功率
                dram_array_power = dram_peak_power * k * dram_array_ratio / 2
                dram_GSA_power = dram_peak_power * k * GSA_ratio
                io_power = dram_peak_power * k * IO_ratio
                pe_power = compute_peak_power * i * pe_ratio / 32
                reg_power = compute_peak_power * i * reg_ratio / 32
                sram_power = buffer_peak_power * j / 2

                new_ptrace=""
                for n_tile in range(16):
                    new_ptrace += f"{pe_power} {reg_power}     "
                new_ptrace += f"{sram_power} {io_power} {sram_power} "
                for n_tile in range(16):
                    new_ptrace += f"{pe_power} {reg_power} "                
                # 根据 dram_ratio 设置不同的 DRAM 功率分布
                if m == 0:
                    dram0, dram1, dram2, dram3 = 1, 0, 0, 0
                elif m == 1:
                    dram0, dram1, dram2, dram3 = 0, 1, 0, 0
                elif m == 2:
                    dram0, dram1, dram2, dram3 = 0, 0, 1, 0
                elif m == 3:
                    dram0, dram1, dram2, dram3 = 0, 0, 0, 1
                elif m == 4:
                    dram0, dram1, dram2, dram3 = 0.25, 0.25, 0.25, 0.25

                dram_array_0_power = dram0 * dram_array_power
                gsa_0_power = dram0 * dram_GSA_power
                dram_array_1_power = dram1 * dram_array_power
                gsa_1_power = dram1 * dram_GSA_power
                dram_array_2_power = dram2 * dram_array_power
                gsa_2_power = dram2 * dram_GSA_power
                dram_array_3_power = dram3 * dram_array_power
                gsa_3_power = dram3 * dram_GSA_power

                new_ptrace += f"{dram_array_0_power} {gsa_0_power} {dram_array_0_power} {dram_array_1_power} {gsa_1_power} {dram_array_1_power} {dram_array_2_power} {gsa_2_power} {dram_array_2_power} {dram_array_3_power} {gsa_3_power} {dram_array_3_power}"

                # 将新的功率信息添加到 ptrace 文件中
                with open(ptrace_dest, "r+") as f:
                    content = f.read()
                    f.seek(0, 0)
                    f.write(content + new_ptrace + "\n")

                #构建并执行 hotspot 命令
                command = [
                    f"{HOTSPOT_DIR}/hotspot",
                    "-c", "3d_architecture.config",
                    "-p", ptrace_dest,
                    "-grid_layer_file", "3d_architecture.lcf",
                    "-model_type", "grid",
                    "-detailed_3D", "on",
                    "-steady_file", os.path.join(sub_outputs_dir, "3d_architecture.steady"),
                    "-grid_steady_file", os.path.join(sub_outputs_dir, "3d_architecture.grid.steady")
                ]
                print(" ".join(command))
                subprocess.run(command)


                # input_file = os.path.join(sub_outputs_dir, "3d_architecture.steady")
                # if os.path.exists(input_file):
                #     with open(input_file, "r") as f:
                #         for line in f:
                #             key, value = line.split()
                #             if key in data:
                #                 data[key] = data[key] + f",{value}"
                #                 print(key,data)
                #             else:
                #                 data[key] = value

# # 将处理后的数据写入最终输出文件
# with open(final_output_file, "w") as f:
#     # 写入标题行
#     f.write(",".join([""] + title) + "\n")
#     for key in data:
#         if key in keywords:
#             values = data[key].lstrip()
#             f.write(f"{key},{values}\n")
