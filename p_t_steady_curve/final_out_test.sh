#!/usr/bin/env bash


#rm -rf outputs
# HOTSPOT_DIR='/home/syhe/sim/HotSpot'

# mkdir outputs/

# echo ${HOTSPOT_DIR}/hotspot -c 3d_architecture.config -p 3d_architecture.ptrace -grid_layer_file 3d_architecture.lcf -model_type grid -detailed_3D on -grid_steady_file outputs/3d_architecture.grid.steady -steady_file outputs/3d_architecture.steady

# #${HOTSPOT_DIR}/hotspot -c 3d_architecture.config -p 3d_architecture.ptrace -grid_layer_file 3d_architecture.lcf -model_type grid -detailed_3D on -steady_file outputs/3d_architecture.steady -grid_steady_file outputs/3d_architecture.grid.steady

# # 定义要提取的关键字
# keywords="layer_0_compute|layer_2_dram_0|layer_4_dram_1|layer_6_dram2|layer_8_dram3"
# file="outputs/3d_architecture.steady"
# # 定义输出文件
# output_file="outputs/output.csv"
# final_output_file="outputs/final_output.csv"

# title="1345"

# grep -E "$keywords" "$file" >> "$output_file"
# grep -E "$keywords" "$file" >> "$output_file"

# echo "数据提取完成，结果已保存到 $output_file"
# echo "$title" > "$final_output_file"
# awk 'NR > 1 {
#     key = $1;
#     value = $2;
#     data[key] = data[key] " " value;
# }
# END {
#     for (key in data) {
#         gsub(/^ /, "", data[key]);
#         print key, data[key];
#     }
# }' "$output_file" > "$final_output_file"

# title="${title} 32"
# echo "$title"
# echo "数据提取及整理完成，结果已保存到 $final_output_file"
# sed -i "1i $title" $final_output_file




# !/usr/bin/env bash

# total power
tdp=40 
# compute/sram power ratio
compute2buffer_ratio=0.3
# logic/dram power ratio
#declare -a logic2dram_ratio=(0.9 0.7 0.5 0.3 0.1)
declare -a logic2dram_ratio=(0.9)
# DRAM power ratio
# 0:  1:0:0:0    1:  0:1:0:0    2:  0:0:1:0   3:  0:0:0:1    4:  1:1:1:1
#declare -a dram_ratio=(0 1 2 3 4)
declare -a dram_ratio=(0)

declare -A data

#rm -rf outputs

#mkdir outputs

final_output_file="outputs/final_output.txt"
> "$final_output_file"
keywords=("layer_0_compute_0" "layer_0_buffer_0" "layer_0_io_core" "layer_0_compute_1" "layer_0_buffer_1" "layer_2_dram_0_array_0" "layer_2_gsa_0" "layer_2_dram_0_array_1"  "layer_4_dram_1_array_0" "layer_4_gsa_1" "layer_4_dram_1_array_1" "layer_6_dram_2_array_0" "layer_6_gsa_2" "layer_6_dram_2_array_1" "layer_8_dram_3_array_0" "layer_8_gsa_3" "layer_8_dram_3_array_1")

title="  "
count=0
for i in "${logic2dram_ratio[@]}"; do

    for j in "${dram_ratio[@]}"; do

        
        echo $count
        outputs_dir="outputs/logic2dram_ratio_${i}_dram_ratio_${j}"

        input_file="${outputs_dir}/3d_architecture.steady"

#        output_file="${outputs_dir}/output.txt"

#        touch "$output_file"

        title="$title logic2dram_ratio_${i}_dram_ratio_${j}"
        echo ""$input_file""
#        grep -E "$keywords" "$input_file" >> "$output_file"
        if [ -f "$input_file" ]; then
            while IFS= read -r line; do
                # 提取关键词和数值
                key=$(echo "$line" | awk '{print $1}')
                value=$(echo "$line" | awk '{print $2}')
              #  echo "$key $values"
                # 将数值添加到关联数组中对应的关键词下
                data["$key"]="${data[$key]} $value"
               # echo "$key $values"
            done < "$input_file"
        fi
        # awk 'NR > 1 {
        #     key = $1;
        #     value = $2;
        #     data[key] = data[key] " " value;
        # }
        # END {
        #     for (key in data) {
        #         gsub(/^ /, "", data[key]);
        #         print key, data[key];
        #     }
        # }' "$output_file" > "$final_output_file"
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

