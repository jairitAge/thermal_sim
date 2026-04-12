# 横向 -> 竖向（每行：单元名 功率）
python3 ptrace_vertical.py to-vertical  inputs_3d/3d_architecture.ptrace  inputs_3d/3d_architecture_edit.txt

# 改完竖向文件后，再横回去给 HotSpot 用
python3 ptrace_vertical.py to-horizontal inputs_3d/3d_architecture_edit.txt  inputs_3d/3d_architecture.ptrace

python3 sync_3d_inputs_for_root_logic.py
bash run.sh 3d