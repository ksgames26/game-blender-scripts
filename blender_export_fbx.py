import bpy
import os
from mathutils import Vector, Euler, Matrix

def export_all_objects_as_fbx():
    """
    导出场景中的所有网格对象为单独的FBX文件
    每个对象都会被重置到原点（位置和旋转都为0）
    """
    
    # 获取当前blend文件的目录，如果没有保存则使用桌面
    blend_filepath = bpy.data.filepath
    if blend_filepath:
        export_dir = os.path.join(os.path.dirname(blend_filepath), "exported_fbx")
    else:
        # 如果文件未保存，使用用户桌面
        import os.path
        desktop = os.path.join(os.path.expanduser("~"), "Desktop")
        export_dir = os.path.join(desktop, "exported_fbx")
    
    # 创建导出目录
    if not os.path.exists(export_dir):
        os.makedirs(export_dir)
    
    # 保存当前选择状态
    original_selection = bpy.context.selected_objects.copy()
    original_active = bpy.context.active_object
    
    # 获取所有网格对象
    mesh_objects = [obj for obj in bpy.context.scene.objects if obj.type == 'MESH']
    
    if not mesh_objects:
        print("场景中没有找到网格对象")
        return
    
    print(f"找到 {len(mesh_objects)} 个网格对象，开始导出...")
    
    for obj in mesh_objects:
        try:
            # 清除所有选择
            bpy.ops.object.select_all(action='DESELECT')
            
            # 选择当前对象
            obj.select_set(True)
            bpy.context.view_layer.objects.active = obj
            
            # 记录原始变换信息
            original_matrix = obj.matrix_world.copy()
            original_location = obj.location.copy()
            original_rotation = obj.rotation_euler.copy()
            original_scale = obj.scale.copy()
            
            print(f"导出对象: {obj.name}")
            print(f"  原始位置: {original_location}")
            print(f"  原始旋转: {original_rotation}")
            print(f"  原始缩放: {original_scale}")
            
            # 复制对象
            bpy.ops.object.duplicate()
            duplicated_obj = bpy.context.active_object
            
            # 确保对象在编辑模式外
            if duplicated_obj.mode != 'OBJECT':
                bpy.ops.object.mode_set(mode='OBJECT')
            
            # 应用当前的变换到网格
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
            
            # 进入编辑模式来移动几何体到原点
            bpy.ops.object.mode_set(mode='EDIT')
            bpy.ops.mesh.select_all(action='SELECT')
            
            # 获取几何体的边界框中心
            bpy.ops.object.mode_set(mode='OBJECT')
            
            # 计算几何体的中心点
            mesh = duplicated_obj.data
            vertices = [duplicated_obj.matrix_world @ v.co for v in mesh.vertices]
            
            if vertices:
                # 计算几何体中心
                center_x = sum(v.x for v in vertices) / len(vertices)
                center_y = sum(v.y for v in vertices) / len(vertices)
                center_z = sum(v.z for v in vertices) / len(vertices)
                geometry_center = Vector((center_x, center_y, center_z))
                
                print(f"  几何体中心: {geometry_center}")
                
                # 进入编辑模式并移动所有顶点
                bpy.ops.object.mode_set(mode='EDIT')
                bpy.ops.mesh.select_all(action='SELECT')
                
                # 将几何体移动到原点
                bpy.ops.transform.translate(value=(-geometry_center.x, -geometry_center.y, -geometry_center.z))
                
                # 退出编辑模式
                bpy.ops.object.mode_set(mode='OBJECT')
            
            # 确保对象变换也在原点
            duplicated_obj.location = Vector((0, 0, 0))
            duplicated_obj.rotation_euler = Euler((0, 0, 0), 'XYZ')
            duplicated_obj.scale = Vector((1, 1, 1))
            
            # 生成文件名（移除特殊字符）
            safe_name = "".join(c for c in obj.name if c.isalnum() or c in (' ', '-', '_')).rstrip()
            if not safe_name:
                safe_name = f"object_{obj.name}"
            
            fbx_filepath = os.path.join(export_dir, f"{safe_name}.fbx")
            
            # 导出FBX
            bpy.ops.export_scene.fbx(
                filepath=fbx_filepath,
                use_selection=True,
                object_types={'MESH'},
                use_mesh_modifiers=True,
                mesh_smooth_type='OFF',
                use_tspace=True,
                global_scale=1.0,
                apply_unit_scale=True,
                axis_forward='-Z',
                axis_up='Y',
                use_mesh_modifiers_render=True,
                bake_space_transform=False
            )
            
            print(f"  已导出到: {fbx_filepath}")
            
            # 删除复制的对象
            bpy.ops.object.delete()
            
        except Exception as e:
            print(f"导出对象 {obj.name} 时出错: {str(e)}")
            import traceback
            traceback.print_exc()
            # 尝试清理可能存在的复制对象
            try:
                if bpy.context.active_object and bpy.context.active_object.name != obj.name:
                    bpy.ops.object.delete()
            except:
                pass
    
    # 恢复原始选择状态
    bpy.ops.object.select_all(action='DESELECT')
    for obj in original_selection:
        if obj.name in bpy.context.scene.objects:
            obj.select_set(True)
    
    if original_active and original_active.name in bpy.context.scene.objects:
        bpy.context.view_layer.objects.active = original_active
    
    print(f"\n导出完成！所有FBX文件保存在: {export_dir}")
    print("每个对象都已重置到原点（位置和旋转为0）")

def export_selected_objects_as_fbx():
    """
    仅导出选中的对象为FBX文件
    """
    selected_objects = [obj for obj in bpy.context.selected_objects if obj.type == 'MESH']
    
    if not selected_objects:
        print("没有选中的网格对象")
        return
    
    # 临时存储所有对象
    all_objects = bpy.context.scene.objects.copy()
    
    # 临时隐藏未选中的对象
    for obj in all_objects:
        if obj not in selected_objects:
            obj.select_set(False)
    
    export_all_objects_as_fbx()

# 主函数
if __name__ == "__main__":
    # 可以选择导出所有对象或仅导出选中的对象
    
    # 导出所有网格对象
    export_all_objects_as_fbx()
    
    # 或者只导出选中的对象（注释掉上面一行，取消注释下面一行）
    # export_selected_objects_as_fbx()
