import os
import subprocess
import util
import shutil


def energy_caculator(compute_peak_power, buffer_peak_power, dram_peak_power, compute_util, buffer_util, dram_util, dram_layer, dram_array_ratio, gsa_ratio, io_ratio):
    dram_array_power = dram_peak_power * dram_util * dram_array_ratio
    dram_GSA_power = dram_peak_power * dram_util * gsa_ratio
    io_power = dram_peak_power * dram_util * io_ratio
    
    pe_power = compute_peak_power * compute_util
    sram_power = buffer_peak_power * buffer_util / 2

    # 根据 dram_ratio 设置不同的 DRAM 功率分布
    if dram_layer == 0:
        dram0, dram1, dram2, dram3 = 1, 0, 0, 0
    elif dram_layer == 1:
        dram0, dram1, dram2, dram3 = 0, 1, 0, 0
    elif dram_layer == 2:
        dram0, dram1, dram2, dram3 = 0, 0, 1, 0
    elif dram_layer == 3:
        dram0, dram1, dram2, dram3 = 0, 0, 0, 1
    elif dram_layer == 4:
        dram0, dram1, dram2, dram3 = 0.25, 0.25, 0.25, 0.25

    dram_array_0_power = dram0 * dram_array_power
    gsa_0_power = dram0 * dram_GSA_power
    dram_array_1_power = dram1 * dram_array_power
    gsa_1_power = dram1 * dram_GSA_power
    dram_array_2_power = dram2 * dram_array_power
    gsa_2_power = dram2 * dram_GSA_power
    dram_array_3_power = dram3 * dram_array_power
    gsa_3_power = dram3 * dram_GSA_power

    return pe_power, sram_power, dram_array_0_power, gsa_0_power, dram_array_1_power, gsa_1_power, dram_array_2_power, gsa_2_power, dram_array_3_power, gsa_3_power

def run(outputs_dir, n_core, n_layer, compute_peak_power, buffer_peak_power, dram_peak_power, n_sample, hetero_en, core_ratio, compute_util, buffer_util, dram_util, dram_layer, dram_array_ratio, gsa_ratio, io_ratio, run_steady = False, run_transient = True, split_grid=False, grid_thermal_map=False, schedule_enable=False):
    
    data={}
    title=[]
    attention_power_rato = 12/64
    for m in dram_layer:
        for i in compute_util:
            for j in buffer_util:
                for k in dram_util:
                        print("------------------------------------------------------------------------------------------")
                        print(f"-----------start compute_util_{i}_buffer_util{j}_dram_util_{k}_layer_{m}-----------------")
                        print("------------------------------------------------------------------------------------------")


                        # 创建子目录
                        sub_outputs_dir = os.path.join(outputs_dir, f"compute_{i}_buffer_{j}_dram_{k}_layer_{m}")
                        os.makedirs(sub_outputs_dir, exist_ok=True)

                        # 计算功率
                        pe_power, sram_power, dram_array_0_power, gsa_0_power, dram_array_1_power, gsa_1_power, dram_array_2_power, \
                        gsa_2_power, dram_array_3_power, gsa_3_power = energy_caculator(compute_peak_power, buffer_peak_power, dram_peak_power, i, j, k, m, dram_array_ratio, gsa_ratio, io_ratio)
                        
                        attention_core_id = util.layout_gen(core_ratio, n_core_x, n_core_y)

                        new_ptrace=""
                        for core_id in range(n_core):
                            if hetero_en:
                                if core_id in attention_core_id:
                                    new_ptrace += f"{pe_power*attention_power_rato} {sram_power*attention_power_rato} {sram_power*attention_power_rato} 0  "
                                    #new_ptrace += f"{pe_power*attention_power_rato} 0 0 {sram_power*attention_power_rato*2} "
                                else:
                                    new_ptrace += f"{pe_power} {sram_power} {sram_power} 0  "
                                   #new_ptrace += f"{pe_power} 0 0 {sram_power*2} "
                            else:
                                new_ptrace += f"{pe_power} {sram_power} {sram_power} 0  "
                               #new_ptrace += f"{pe_power} 0 0 {sram_power*2} "

                        # for n2 in range(n_core):
                        #     new_ptrace += f"{dram_array_0_power} {gsa_0_power} {dram_array_0_power} "

                        # for n3 in range(n_core):
                        #     new_ptrace += f"{dram_array_1_power} {gsa_1_power} {dram_array_1_power} "

                        # for n4 in range(n_core):
                        #     new_ptrace += f"{dram_array_2_power} {gsa_2_power} {dram_array_2_power} "

                        # for n5 in range(n_core):
                        #     new_ptrace += f"{dram_array_3_power} {gsa_3_power} {dram_array_3_power} "
                        for dram0_id in range(n_core):
                            if schedule_enable:
                                if dram0_id in [5, 6, 9, 10]:
                                    new_ptrace += f"{dram_array_0_power*0.2} "
                                else:
                                    new_ptrace += f"{dram_array_0_power} "
                            else:
                                new_ptrace += f"{dram_array_0_power} "

                        for dram1_id in range(n_core):
                            if schedule_enable:
                                if dram1_id in [5, 6, 9, 10]:
                                    new_ptrace += f"{dram_array_1_power*0.2} "
                                else:
                                    new_ptrace += f"{dram_array_1_power} "
                            else:
                                new_ptrace += f"{dram_array_1_power} "  

                        for dram2_id in range(n_core):
                            if schedule_enable:
                                if dram2_id in [5, 6, 9, 10]:
                                    new_ptrace += f"{dram_array_2_power*0.2} "
                                else:
                                    new_ptrace += f"{dram_array_2_power} "
                            else:
                                new_ptrace += f"{dram_array_2_power} "

                        for dram3_id in range(n_core):
                            if schedule_enable:
                                if dram3_id in [5, 6, 9, 10]:
                                    new_ptrace += f"{dram_array_3_power*0.2} "
                                else:
                                    new_ptrace += f"{dram_array_3_power} "
                            else:
                                new_ptrace += f"{dram_array_3_power} "

                        # # 将新的功率信息添加到 ptrace 文件中
                        ptrace_src = "3d_architecture.ptrace"
                        ptrace_dest = os.path.join(sub_outputs_dir, "power.ptrace")
                        shutil.copyfile(ptrace_src, ptrace_dest)
                        with open(ptrace_dest, "r+") as f:
                            content = f.read()
                            f.seek(0, 0)
                            f.write(content + new_ptrace + "\n")

                        if run_steady:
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

                        if run_transient:
                            command = [
                                f"{HOTSPOT_DIR}/hotspot",
                                "-c", "3d_architecture.config",
                                "-p", os.path.join(sub_outputs_dir, "trans_power.ptrace"),
                                "-grid_layer_file", "3d_architecture.lcf",
                                "-init_file", os.path.join(sub_outputs_dir, "3d_architecture.steady"),
                                "-model_type", "grid",
                                "-detailed_3D", "on",
                                "-o", os.path.join(sub_outputs_dir, "3d_architecture.transient"),
                                "-grid_transient_file", os.path.join(sub_outputs_dir, "3d_architecture.grid.ttrace")
                            ]
                            print(" ".join(command))
                            subprocess.run(command)

                        if grid_thermal_map:
                            command = [
                                f"{HOTSPOT_DIR}/scripts/split_grid_steady.py",
                                os.path.join(sub_outputs_dir, "3d_architecture.grid.steady"),
                                "1",
                                "64",
                                "64",
                                f"{sub_outputs_dir}"
                                ]
                            print(" ".join(command))
                            subprocess.run(command)

                            command = [
                                f"{HOTSPOT_DIR}/scripts/grid_thermal_map.py",
                                "3d_logic.flp",
                                os.path.join(sub_outputs_dir, "3d_architecture_layer0.grid.steady"),
                                "64",
                                "64",
                                os.path.join(sub_outputs_dir, "layer0.png")
                            ]
                            print(" ".join(command))
                            subprocess.run(command)

                            # for l in range (n_layer):
                            #     flp_file = f"3d_dram_{l}.flp"
                            #     input_file = f"3d_architecture_layer{2+2*l}.grid.steady"
                            #     output_file = f"layer{2+2*l}.png"

                            #     command = [
                            #         f"{HOTSPOT_DIR}/scripts/grid_thermal_map.py",
                            #         flp_file,
                            #         os.path.join(sub_outputs_dir, input_file),
                            #         "64",
                            #         "64",
                            #         os.path.join(sub_outputs_dir, output_file)
                            #     ]
                            #     print(" ".join(command))
                            #     subprocess.run(command)

                        # if m == 0 or m == 3:
                        #     steady_file = os.path.join(sub_outputs_dir, "3d_architecture.steady")
                        #     data = util.data2csv(steady_file,data)
                        #     title.append(f"compute_{i}_buffer_{j}_dram_{k}_layer_{m}")

                        steady_file = os.path.join(sub_outputs_dir, "3d_architecture_layer0.grid.steady")
                        max_temp = util.find_max_tem(steady_file)
                        print(f"max_temp: {max_temp}")
                        title.append(f"compute_{i}_buffer_{j}_dram_{k}_layer_{m}")

    return data,title

if __name__ == "__main__":

    HOTSPOT_DIR = "/home/syhe/sim/HotSpot"
    # total power
    pe_x = 64
    pe_y = 32
    utilization = 1.25
    mac_power = 320
    # w_reg_power = 270
    # in_reg_power = 270
    # out_reg_power = 270
    w_reg_power = 273.69
    in_reg_power = 202.50
    out_reg_power = 143.44
    reg_power = w_reg_power+in_reg_power+out_reg_power
    buffer_power = 89.130
    dram_power = 85.940*0


    # #GPT3_66B 32 BATCH HOMO  
    # utilization = 1
    # mac_power = 320
    # w_reg_power = 139.22
    # in_reg_power = 0
    # out_reg_power = 0
    # reg_power = w_reg_power+in_reg_power+out_reg_power
    # buffer_power = 283.39
    # dram_power = 588.19

    ##llama 32b 48c    
    # mac_power = 320
    # w_reg_power = 136.05
    # in_reg_power = 0
    # out_reg_power = 0
    # reg_power = w_reg_power+in_reg_power+out_reg_power
    # buffer_power = 489.41
    # dram_power = 710.26

    compute_peak_power = utilization*pe_x*pe_y*(mac_power+reg_power)/1e6 #16TFLOPS
    buffer_peak_power = utilization*pe_x*pe_y*buffer_power/1e6  #1TB/S
    dram_peak_power = utilization*pe_x*pe_y*dram_power/1e6 #1TB/S
    n_core_x = 6
    n_core_y = 8
    n_core = n_core_x * n_core_y
    n_layer = 4
    
    core_width = 0.006
    core_height = 0.00375
    # compute/sram power ratio
    #compute2buffer_ratio = 0.6
    #print(compute_peak_power*32+buffer_peak_power*32, dram_peak_power*32)
    # micro 2017 fine-grained dram
    # dram internal power: row activation: data from row buffer to GSA : data from GSA to IO = 909/1024 : 1.51 ：1.71 = 0.89：1.51：1.17 (SeDRAM ignores GSA to IO)
    #example_e_act = 0.89
    #example_e_gsa = 1.51
    example_e_act = 1
    example_e_gsa = 0
    example_e_io = 0
    example_e_sum = example_e_act + example_e_gsa + example_e_io

    dram_array_energy_ratio = example_e_act / example_e_sum
    gsa_energy_ratio = example_e_gsa / example_e_sum
    io_energy_ratio = example_e_io / example_e_sum

    # logic/dram power ratio
    #compute_util = [1, 0.75, 0.5, 0.25]
    compute_util = [1]
    #buffer_util = [1, 0.75, 0.5, 0.25]
    buffer_util = [1]
    #dram_util = [1, 0.75, 0.5, 0.25]
    dram_util = [1]

    # DRAM power ratio
    # 0:  1:0:0:0    1:  0:1:0:0    2:  0:0:1:0   3:  0:0:0:1    4:  1:1:1:1
    #dram_layer = [0,3]
    dram_layer = [0]


    
    #gsa_area_ratio = 0.111
    gsa_area_ratio = 0
    #mc_area_ratio = 0.18
    dram_tsv_area_ratio = 0.005

    # pe_area = 263.177
    # reg_area = 329.87
    # sram_area = 1184440
    # total_area = core_height*core_width
    # compute_area = pe_x*pe_y*(pe_area+reg_area) / 1e12
    pe_area = 263.177
    reg_area = 120
    sram_area = 1184440
    total_area = core_height*core_width
    compute_area = pe_x*pe_y*2*(pe_area+reg_area*3) / 1e12
    sram_area = sram_area / 1e12
    compute_area_ratio = compute_area/total_area
    sram_area_ratio = sram_area/total_area
    mc_area_ratio = 1-sram_area_ratio-compute_area_ratio

    #compute_area_ratio = 0.25
    logic_file = "3d_logic.flp"
    tsv_file = "3d_TSV.flp"
    trace_file=f"3d_architecture.ptrace"
    tim_file=f"3d_TIM.flp"
    outputs_dir = "outputs_16TFOPS_1TBS_512GBS"
    final_output_file = os.path.join(outputs_dir, "final_output.csv")
 

    n_sample = 2
    core_ratio = 5
    #core_ratio = [5,3,2]
    hetero_en = False
    file_name = ["3d_logic.flp","3d_TSV.flp","3d_dram_0.flp","3d_dram_1.flp","3d_dram_2.flp","3d_dram_3.flp","3d_TIM.flp","3d_architecture.ptrace"]

    for file in file_name:
        if os.path.exists(file):    
            os.remove(file)

    util.flp_gen(n_layer, core_width, core_height, n_core_x, n_core_y, logic_file, tsv_file, tim_file, gsa_area_ratio, mc_area_ratio, dram_tsv_area_ratio, compute_area_ratio)

    util.ptrace_gen(n_layer, n_core_x, n_core_y, trace_file)

    keywords_logic, keywords_dram = util.keyword_gen(n_layer, n_core_x, n_core_y, hotspot_only=False)

    data, title = run(outputs_dir, n_core, n_layer, compute_peak_power, buffer_peak_power, dram_peak_power, n_sample, hetero_en, core_ratio, compute_util, buffer_util, dram_util, dram_layer, dram_array_energy_ratio, gsa_energy_ratio, io_energy_ratio, run_steady = True, run_transient = False, grid_thermal_map = True, schedule_enable=False)

    #util.merge_data(data, title, keywords_logic, final_output_file)
    # util.merge_data(data, title, keywords_dram[0], final_output_file)
    # util.merge_data(data, title, keywords_dram[1], final_output_file)
    # util.merge_data(data, title, keywords_dram[2], final_output_file)

    # util.merge_data(data, title, keywords_dram[3], final_output_file)
