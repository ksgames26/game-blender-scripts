# game-blender-scripts
一些blender工具类脚本

## 导出脚本：blender_export_fbx.py

此脚本用于将 Blender 场景中的所有网格对象（或选中的网格对象）分别导出为 FBX 文件。每个对象会被重置到原点（位置和旋转为 0），并单独保存到 `exported_fbx` 文件夹。

### 用法

1. 将 `blender_export_fbx.py` 放入 Blender 的脚本目录或直接在 Blender 的文本编辑器中打开。
2. 运行脚本后，会自动导出所有网格对象为 FBX 文件，文件保存在当前 blend 文件同级目录下的 `exported_fbx` 文件夹。如果 blend 文件未保存，则导出到桌面。
3. 如需只导出选中的对象，可注释掉 `export_all_objects_as_fbx()`，取消注释 `export_selected_objects_as_fbx()`。

### 主要功能

- 支持批量导出所有网格对象为单独的 FBX 文件。
- 导出前自动将对象和几何体移动到原点。
- 自动创建导出文件夹。
- 支持只导出选中的对象。

### 示例代码片段

```python
# 导出所有网格对象
export_all_objects_as_fbx()

# 或者只导出选中的对象（注释掉上面一行，取消注释下面一行）
# export_selected_objects_as_fbx()
```

更多细节请参考脚本源码。