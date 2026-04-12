# !/usr/bin/env bash

HOTSPOT_DIR="/home/syhe/sim/HotSpot"
# total power
tdp=40 
# compute/sram power ratio
compute2buffer_ratio=0.6

# micro 2017 fine-grained dram
# dram internal power: row activation: data from row buffer to GSA : data from GSA to IO = 909/1024 : 1.51 ：1.71 = 0.89：1.51：1.17 (SeDRAM ignores GSA to IO)
example_e_act=0.89
example_e_gsa=1.51
example_e_io=1.17
dram_array_ratio= # dram array
GSA_ratio=0.42 # dram gsa
IO_ratio=0.33 # io in logic
# logic/dram power ratio
declare -a logic2dram_ratio=(0.9 0.7 0.5 0.3)

# DRAM power ratio
# 0:  1:0:0:0    1:  0:1:0:0    2:  0:0:1:0   3:  0:0:0:1    4:  1:1:1:1
declare -a dram_ratio=(0 1 2 3 4)

declare -A data

rm -rf outputs

mkdir outputs

final_output_file="outputs/final_output.txt"

> "$final_output_file"

keywords=("layer_0_compute_0" "layer_0_buffer_0" "layer_0_io_core" "layer_0_compute_1" "layer_0_buffer_1" "layer_2_dram_0_array_0" "layer_2_gsa_0" "layer_2_dram_0_array_1"  "layer_4_dram_1_array_0" "layer_4_gsa_1" "layer_4_dram_1_array_1" "layer_6_dram_2_array_0" "layer_6_gsa_2" "layer_6_dram_2_array_1" "layer_8_dram_3_array_0" "layer_8_gsa_3" "layer_8_dram_3_array_1")
title="  "

for i in "${logic2dram_ratio[@]}"; do

    for j in "${dram_ratio[@]}"; do

        echo "------------------------------------------------------------------------------------------"
        echo "---------------------start logic2dram_ratio_${i}_dram_ratio_${j}--------------------------"
        echo "------------------------------------------------------------------------------------------"

        mkdir -p outputs/logic2dram_ratio_${i}_dram_ratio_${j}

        outputs_dir="outputs/logic2dram_ratio_${i}_dram_ratio_${j}"

#        sed -i '2d' 3d_architecture.ptrace

        cp 3d_architecture.ptrace ${outputs_dir}/power.ptrace

        chmod 777 ${outputs_dir}/power.ptrace

        dram_power=$(echo "$tdp * (1-$i) " | bc)

        dram_array_power=$(echo "$dram_power * $dram_array_ratio /2" | bc)

        dram_GSA_ratio=$(echo "$dram_power * $GSA_ratio " | bc)

        io_power=$(echo "$dram_power * $IO_ratio " | bc)
        
        compute_power=$(echo "$tdp * $i * $compute2buffer_ratio / 2" | bc)

        sram_power=$(echo "$tdp * $i * (1-$compute2buffer_ratio) / 2" | bc)

        new_ptrace="$compute_power $sram_power $io_power $sram_power $compute_power"

        case ${j} in
            0)
            dram0=1
            dram1=0
            dram2=0
            dram3=0
            ;;
            1)
            dram0=0
            dram1=1
            dram2=0
            dram3=0
            ;;
            2)
            dram0=0
            dram1=0
            dram2=1
            dram3=0
            ;;
            3)
            dram0=0
            dram1=0
            dram2=0
            dram3=1
            ;;
            4)
            dram0=0.25
            dram1=0.25
            dram2=0.25
            dram3=0.25
            ;;
        esac

        dram_array_0_power=$(echo "$dram0 * $dram_array_power " | bc)

        gsa_0_power=$(echo "$dram0 * $dram_GSA_ratio " | bc)

        dram_array_1_power=$(echo "$dram1 * $dram_array_power " | bc)

        gsa_1_power=$(echo "$dram0 * $dram_GSA_ratio " | bc)

        dram_array_2_power=$(echo "$dram2 * $dram_array_power " | bc)

        gsa_2_power=$(echo "$dram0 * $dram_GSA_ratio " | bc)

        dram_array_3_power=$(echo "$dram3 * $dram_array_power " | bc)

        gsa_3_power=$(echo "$dram0 * $dram_GSA_ratio " | bc)

        new_ptrace="$new_ptrace   $dram_array_0_power $gsa_0_power $dram_array_0_power   $dram_array_1_power $gsa_1_power $dram_array_1_power   $dram_array_2_power $gsa_2_power $dram_array_2_power   $dram_array_3_power $gsa_3_power $dram_array_3_power"

        sed -i "1a $new_ptrace" outputs/logic2dram_ratio_${i}_dram_ratio_${j}/power.ptrace

        echo "${HOTSPOT_DIR}/hotspot -c 3d_architecture.config -p ${outputs_dir}/power.ptrace -grid_layer_file 3d_architecture.lcf -model_type grid -detailed_3D on -steady_file ${outputs_dir}/3d_architecture.steady -grid_steady_file ${outputs_dir}/3d_architecture.grid.steady"

        ${HOTSPOT_DIR}/hotspot -c 3d_architecture.config -p ${outputs_dir}/power.ptrace -grid_layer_file 3d_architecture.lcf -model_type grid -detailed_3D on -steady_file ${outputs_dir}/3d_architecture.steady -grid_steady_file ${outputs_dir}/3d_architecture.grid.steady

        title=" $title logic2dram_ratio_${i}_dram_ratio_${j}"

        input_file="${outputs_dir}/3d_architecture.steady"

        if [ -f "$input_file" ]; then
            while IFS= read -r line; do
                # 提取关键词和数值
                key=$(echo "$line" | awk '{print $1}')
                value=$(echo "$line" | awk '{print $2}')
                # 将数值添加到关联数组中对应的关键词下
                data["$key"]="${data[$key]} $value"
            done < "$input_file"
        fi

    done
done

for key in "${!data[@]}"; do
    # 去除开头的空格
    for target_key in "${keywords[@]}"; do
    # 检查关键词是否在要处理的关键词列表中
        if [ "$key" == "$target_key" ]; then
            values=$(echo "${data[$key]}" | sed 's/^ //')
            echo "$key $values" >> "$final_output_file"
        fi
    done
done


sed -i "1i $title" $final_output_file

# # 遍历数组
# for fruit in "${fruits[@]}"; do
#     echo "Fruit: $fruit"
# done
#sed -i '2d' 3d_architecture.ptrace

# new_content="compute bu132165"
# sed -i "1a $new_content" 3d_architecture.ptrace > e.ptrace


#!/bin/bash
# load_file=load_256.txt
# compute_file=compute_256.txt
# build_dir=build
# n_core=1
# arch=""
# target=""
# make_cmd=""
# declare -a SIZE=(32 64 96 128 160 192 224 256)
# result_dir=result_32

# while getopts "a:t:" opt; do 
#     case ${opt} in
#         a) arch=${OPTARG};;
#         t) target=${OPTARG};;
#         *) echo "未知选项: -${OPTARG}" ;;  # 处理未知选项
#     esac
# done

# mkdir -p ${result_dir}/${SIZE[0]}_${SIZE[7]}

# if [ "${arch}" == "cpu" ];then
# make_cmd="run_cpu"
# n_core=1
# elif [ "${arch}" == "cim" ];then
# make_cmd="run_cim"
# n_core=16
# else
#     echo "Error No arch"
# fi

# echo -e "\n****** SIMULATION STARTED ******\\n"
# count=1
# for i in "${SIZE[@]}";
# do
#     echo -e "make ${make_cmd} ARCH=${arch}_${target} TARGET=${target} ROW=${i} N_CORE=${n_core}"
#     make ${make_cmd} ARCH=${arch}_${target} TARGET=${target} ROW=${i} N_CORE=${n_core}

#     echo -e "result add to ${result_dir}/${SIZE[0]}_${SIZE[7]}/${arch}_${target}.txt"
# #    cat $result_dest/${arch}_${target}/sim.out | grep "Cycles" | awk -F'|' '{print $2 ","}'>> "${arch}_${target}.txt"
#     cat "${build_dir}/${arch}_${target}/sim.out" | grep "Cycles" | awk -F'|' '{ printf "%s,", $2;}'| tr -d ' ' >> "${result_dir}/${SIZE[0]}_${SIZE[7]}/${arch}_${target}.txt"
#     if ((count%16==0));then
#     echo "" >> "${result_dir}/${SIZE[0]}_${SIZE[7]}/${arch}_${target}.txt"
#     fi
#     ((count++))
# done

# echo -e "\n****** SIMULATION COMPLETED ******\\n"
