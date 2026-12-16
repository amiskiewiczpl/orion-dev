from wagtail import hooks

from home.admin_dashboard import OrionDashboardPanel


@hooks.register("construct_homepage_panels")
def add_orion_dashboard_panel(request, panels):
    panels.insert(0, OrionDashboardPanel())
