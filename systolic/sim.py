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

def run(HOTSPOT_DIR, outputs_dir, n_core_x, n_core_y, n_layer, compute_peak_power, buffer_peak_power, dram_peak_power, n_sample, hetero_en, core_ratio, compute_util, buffer_util, dram_util, dram_layer, dram_array_ratio, gsa_ratio, io_ratio, run_steady = False, run_transient = True, split_grid=False, grid_thermal_map=False, schedule_enable=False):
    
    n_core = n_core_x * n_core_y
    attention_power_rato = 12/64

    print("------------------------------------------------------------------------------------------")
    print(f"-----------start sample: {n_sample}  compute_util:{compute_util}  core_ratio: {core_ratio}-----")
    print("------------------------------------------------------------------------------------------")


    # 创建子目录
    sub_outputs_dir = os.path.join(outputs_dir, f"sample_{n_sample}_compute_util{compute_util}_core_ratio{core_ratio}")
    os.makedirs(sub_outputs_dir, exist_ok=True)

    # 计算功率
    pe_power, sram_power, dram_array_0_power, gsa_0_power, dram_array_1_power, gsa_1_power, dram_array_2_power, \
    gsa_2_power, dram_array_3_power, gsa_3_power = energy_caculator(compute_peak_power, buffer_peak_power, dram_peak_power, compute_util, buffer_util, dram_util, dram_layer, dram_array_ratio, gsa_ratio, io_ratio)
    

    attention_core_id = util.layout_gen(core_ratio, n_core_x, n_core_y)
    new_ptrace=""
    performance = compute_util*(n_core*(core_ratio*1 + attention_power_rato))/(1+core_ratio)

    for core_id in range(n_core):
        if hetero_en:
            if core_id in attention_core_id:
                new_ptrace += f"{pe_power*attention_power_rato} {sram_power*attention_power_rato} {sram_power*attention_power_rato} 0  "
            else:
                new_ptrace += f"{pe_power} {sram_power} {sram_power} 0  "
        else:
            new_ptrace += f"{pe_power} {sram_power} {sram_power} 0  "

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

    if grid_thermal_map:
        command = [
            f"{HOTSPOT_DIR}/scripts/split_grid_steady.py",
            os.path.join(sub_outputs_dir, "3d_architecture.grid.steady"),
            f"{2*(1+n_layer)+2}",
            "64",
            "64",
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



    steady_file = os.path.join(sub_outputs_dir, "3d_architecture_layer0.grid.steady")
    max_temp = util.find_max_tem(steady_file)
    print(f"max_temp: {max_temp}")
    print(f"performance: {performance}")

    return max_temp, performance


