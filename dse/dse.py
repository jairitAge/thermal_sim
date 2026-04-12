import os
import util
import sim
from datetime import datetime, timezone
HOTSPOT_DIR = "/home/syhe/sim/HotSpot"
# total power
pe_x = 64
pe_y = 32

# mac_power = 320
# w_reg_power = 273.69
# in_reg_power = 202.50
# out_reg_power = 143.44
# reg_power = w_reg_power+in_reg_power+out_reg_power
# buffer_power = 89.13
# dram_power = 85.94


# ##llama 32b 48c
# utilization = 0.9026
# mac_power = 320
# w_reg_power = 136.05
# in_reg_power = 0
# out_reg_power = 0
# reg_power = w_reg_power+in_reg_power+out_reg_power
# buffer_power = 489.41
# dram_power = 710.26


##llama 32b 48c
utilization = 1
mac_power = 320
w_reg_power = 139.22
in_reg_power = 0
out_reg_power = 0
reg_power = w_reg_power+in_reg_power+out_reg_power
buffer_power = 283.39
dram_power = 588.19


compute_peak_power = utilization*pe_x*pe_y*(mac_power+reg_power)/1e6 #16TFLOPS
#compute_peak_power = 2
buffer_peak_power = utilization*pe_x*pe_y*buffer_power/1e6  #1TB/S
dram_peak_power = utilization*pe_x*pe_y*dram_power/1e6 #1TB/S

n_layer = 4

core_width = 0.004
core_height = 0.0025

example_e_act = 1
example_e_gsa = 0
example_e_io = 0
example_e_sum = example_e_act + example_e_gsa + example_e_io

dram_array_energy_ratio = example_e_act / example_e_sum
gsa_energy_ratio = example_e_gsa / example_e_sum
io_energy_ratio = example_e_io / example_e_sum



buffer_util = 1
dram_util = 1

dram_layer = 4


gsa_area_ratio = 0

dram_tsv_area_ratio = 0.005

pe_area = 263.177
reg_area = 120
sram_area = 1184440
total_area = core_height*core_width
compute_area = pe_x*pe_y*1.2*(pe_area+reg_area*3) / 1e12
sram_area = sram_area / 1e12
compute_area_ratio = compute_area/total_area
sram_area_ratio = sram_area/total_area
mc_area_ratio = 1-sram_area_ratio-compute_area_ratio



logic_file = "3d_logic.flp"
tsv_file = "3d_TSV.flp"
trace_file=f"3d_architecture.ptrace"
tim_file=f"3d_TIM.flp"
outputs_dir = os.path.abspath("dse_411")
final_output_file = os.path.join(outputs_dir, "final_output.csv")


# n_core_x = 6
# n_core_y = 12
# n_core = n_core_x * n_core_y
n_core_x = 6


core_y = [8,10,12]
n_sample = 25
iter_core_ratio = [5,3]
iter_compute_util = [1,1.05,1.1,1.15,1.2,1.25,1.3,1.35,1.4,1.45,1.5]
hetero_en = True
file_name = ["3d_logic.flp","3d_TSV.flp","3d_dram_0.flp","3d_dram_1.flp","3d_dram_2.flp","3d_dram_3.flp","3d_TIM.flp","3d_architecture.ptrace"]
lcf_file = "3d_architecture.lcf"
for file in file_name:
    if os.path.exists(file):    
        os.remove(file)

gpt_48_outputs_dir = os.path.abspath("gpt_dse_48")
gpt_final_48_output_file = os.path.join(gpt_48_outputs_dir, "gpt_final_48_output.csv")
gpt_60_outputs_dir = os.path.abspath("gpt_dse_60")
gpt_final_60_output_file = os.path.join(gpt_60_outputs_dir, "gpt_final_60_output.csv")
gpt_72_outputs_dir = os.path.abspath("gpt_dse_72")
gpt_final_72_output_file = os.path.join(gpt_72_outputs_dir, "gpt_final_72_output.csv")

llama_48_outputs_dir = os.path.abspath("llama_dse_48")
llama_final_48_output_file = os.path.join(llama_48_outputs_dir, "llama_final_48_output.csv")
llama_60_outputs_dir = os.path.abspath("llama_dse_60")
llama_final_60_output_file = os.path.join(llama_60_outputs_dir, "llama_final_60_output.csv")
llama_72_outputs_dir = os.path.abspath("llama_dse_72")
llama_final_72_output_file = os.path.join(llama_72_outputs_dir, "llama_final_72_output.csv")

def dse_run(llm_type, final_output_file, n_core_x, n_core_y, ratio, compute_util, sample):
    n_core = n_core_x * n_core_y
    # file_name = ["3d_logic.flp","3d_TSV.flp","3d_dram_0.flp","3d_dram_1.flp","3d_dram_2.flp","3d_dram_3.flp","3d_TIM.flp","3d_architecture.ptrace"]

    # for file in file_name:
    #     if os.path.exists(file):    
    #         os.remove(file)
    if llm_type == "gpt":
        if n_core_y == 8:
            temp_outputs_dir = gpt_48_outputs_dir
            temp_final_output_file = gpt_final_48_output_file
        elif n_core_y == 10:
            temp_outputs_dir = gpt_60_outputs_dir
            temp_final_output_file = gpt_final_60_output_file
        elif n_core_y == 12:
            temp_outputs_dir = gpt_72_outputs_dir
            temp_final_output_file = gpt_final_72_output_file
    elif llm_type == "llama":
        if n_core_y == 8:
            temp_outputs_dir = llama_48_outputs_dir
            temp_final_output_file = llama_final_48_output_file
        elif n_core_y == 10:
            temp_outputs_dir = llama_60_outputs_dir
            temp_final_output_file = llama_final_60_output_file
        elif n_core_y == 12:
            temp_outputs_dir = llama_72_outputs_dir
            temp_final_output_file = llama_final_72_output_file


    hetero_compute_util = util.util(ratio, compute_util)
    safe_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    sub_outputs_dir = os.path.join(temp_outputs_dir, f"{safe_time}_sample_{sample}_compute_util_{compute_util}_n_core_{n_core}_core_ratio{ratio}")
    os.makedirs(sub_outputs_dir, exist_ok=True)
    util.modify_lcf_paths(lcf_file, sub_outputs_dir)
    util.flp_gen(n_layer, core_width, core_height, n_core_x, n_core_y, sub_outputs_dir, logic_file, tsv_file, tim_file, gsa_area_ratio, mc_area_ratio, dram_tsv_area_ratio, compute_area_ratio)
    util.ptrace_gen(sub_outputs_dir, n_layer, n_core_x, n_core_y, trace_file)
    max_temp, performance = sim.run(HOTSPOT_DIR, sub_outputs_dir, n_core_x, n_core_y, n_layer, compute_peak_power, buffer_peak_power, dram_peak_power, sample, hetero_en, ratio, hetero_compute_util, buffer_util, dram_util, dram_layer,\
                        dram_array_energy_ratio, gsa_energy_ratio, io_energy_ratio, run_steady = True, run_transient = False, grid_thermal_map = True, schedule_enable=False)

    util.save_temperature_to_csv(temp_final_output_file, sample, n_core, ratio, compute_util,max_temp, performance)


dse_run("gpt", final_output_file, n_core_x, 8, 5, 1, 1)

# args = []
# for n_core_y in core_y:
#     for ratio in iter_core_ratio:
#         for compute_util in iter_compute_util:
#             for sample in range(n_sample):
#                 arg = (n_core_y, ratio, compute_util, sample)
#                 args.append(arg)

# import joblib

# results = joblib.Parallel(n_jobs=None)(
#     joblib.delayed(dse_run)(final_output_file, n_core_x, *arg) for arg in args
# )

# for n_core_y in core_y:
#     for ratio in iter_core_ratio:
#         for compute_util in iter_compute_util:
#             for sample in range(n_sample):

#                 n_core = n_core_x * n_core_y
#                 file_name = ["3d_logic.flp","3d_TSV.flp","3d_dram_0.flp","3d_dram_1.flp","3d_dram_2.flp","3d_dram_3.flp","3d_TIM.flp","3d_architecture.ptrace"]

#                 for file in file_name:
#                     if os.path.exists(file):    
#                         os.remove(file)

#                 util.flp_gen(n_layer, core_width, core_height, n_core_x, n_core_y, logic_file, tsv_file, tim_file, gsa_area_ratio, mc_area_ratio, dram_tsv_area_ratio, compute_area_ratio)
#                 util.ptrace_gen(n_layer, n_core_x, n_core_y, trace_file)
#                 max_temp, performance = sim.run(HOTSPOT_DIR, outputs_dir, n_core_x, n_core_y, n_layer, compute_peak_power, buffer_peak_power, dram_peak_power, sample, hetero_en, ratio, compute_util, buffer_util, dram_util, dram_layer,\
#                                    dram_array_energy_ratio, gsa_energy_ratio, io_energy_ratio, run_steady = False, run_transient = False, grid_thermal_map = False, schedule_enable=False)

#                 util.save_temperature_to_csv(final_output_file, sample, n_core, ratio, max_temp, performance)

