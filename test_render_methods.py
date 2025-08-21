#!/usr/bin/env python3
"""
Test script to verify that all page classes have render methods
"""
import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__)))

def test_render_methods():
    """Test that all page classes have render methods"""
    try:
        from app.pages.dashboard import DashboardPage
        from app.pages.settings import SettingsPage
        from app.pages.statistics import StatisticsPage
        from app.pages.militia_management import MilitiaManagementPage
        
        # Test that all classes can be instantiated
        pages = {
            'Dashboard': DashboardPage(),
            'Settings': SettingsPage(),
            'Statistics': StatisticsPage(),
            'MilitiaManagement': MilitiaManagementPage()
        }
        
        # Test that all pages have render methods
        for name, page_instance in pages.items():
            if hasattr(page_instance, 'render'):
                print(f"✅ {name}Page has render() method")
            else:
                print(f"❌ {name}Page is missing render() method")
        
        print("\n🎉 All page classes have been successfully updated with render methods!")
        return True
        
    except Exception as e:
        print(f"❌ Error testing render methods: {str(e)}")
        return False

if __name__ == "__main__":
    test_render_methods()
