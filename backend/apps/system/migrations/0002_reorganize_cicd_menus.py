# Generated manually for menu reorganization

from django.db import migrations


def reorganize_cicd_menus(apps, schema_editor):
    """将 CI/CD 相关内容整合到 CICD 菜单下"""
    Permission = apps.get_model('system', 'Permission')

    # 获取或创建 CICD 父菜单
    cicd_menu, created = Permission.objects.get_or_create(
        code='cicd-parent',
        defaults={
            'name': 'CICD',
            'type': 'menu',
            'path': '/cicd',
            'component': '',
            'icon': 'Operation',
            'sort': 30,
            'status': True,
            'parent': None
        }
    )
    print(f'CICD menu: {cicd_menu.id}, created={created}')

    # 需要整合的父菜单 code 列表（将这些父菜单下的所有子菜单移到 cicd-parent 下）
    parent_codes = ['jenkins', 'repository', 'cicd', 'deploy']

    updated_count = 0
    for parent_code in parent_codes:
        # 找到这些父菜单
        parent_menu = Permission.objects.filter(code=parent_code, type='menu').first()
        if parent_menu:
            # 将所有子菜单的父级设置为 cicd-menu
            children = Permission.objects.filter(parent=parent_menu, is_deleted=False, status=True)
            for child in children:
                child.parent = cicd_menu
                child.save()
                print(f'Moved {child.code} -> cicd-parent')
                updated_count += 1
            # 删除空的父菜单
            parent_menu.delete()
            print(f'Deleted empty parent menu: {parent_code}')

    print(f'Total moved: {updated_count} menus')


def rollback_menus(apps, schema_editor):
    """回滚"""
    Permission = apps.get_model('system', 'Permission')
    
    # 重新创建被删除的父菜单
    parent_menus_data = [
        ('jenkins', 'Jenkins管理'),
        ('repository', '模板库'),
        ('cicd', 'CI/CD'),
        ('deploy', '发布系统'),
    ]
    
    for code, name in parent_menus_data:
        parent = Permission.objects.create(
            code=code,
            name=name,
            type='menu',
            status=True,
            sort=40
        )
        print(f'Recreated parent menu: {code}')
        
        # 将子菜单移回来
        Permission.objects.filter(parent__code='cicd-parent').update(parent=parent)
    
    # 删除 cicd-parent
    Permission.objects.filter(code='cicd-parent').delete()
    print('Rolled back successfully')


class Migration(migrations.Migration):

    dependencies = [
        ('system', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(reorganize_cicd_menus, rollback_menus),
    ]
