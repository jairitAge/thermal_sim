HOTSPOT_DIR="/home/syhe/sim/HotSpot"
outputs_dir="."

echo "${HOTSPOT_DIR}/hotspot -c 3d_architecture.config -p ${outputs_dir}/3d_architecture.ptrace -grid_layer_file 3d_architecture.lcf -model_type grid -detailed_3D on -steady_file ${outputs_dir}/3d_architecture.steady -grid_steady_file ${outputs_dir}/3d_architecture.grid.steady
"
${HOTSPOT_DIR}/hotspot -c 3d_architecture.config -p ${outputs_dir}/3d_architecture.ptrace -grid_layer_file 3d_architecture.lcf -model_type grid -detailed_3D on -steady_file ${outputs_dir}/3d_architecture.steady -grid_steady_file ${outputs_dir}/3d_architecture.grid.steady
