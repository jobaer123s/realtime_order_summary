{
    "name": "Order Summary Real-Time Demo",
    "version": "1.0",
    "category": "Custom",
    "summary": "Real-time order summary API with WebSocket notifications",
    "depends": ["base", "stock", "bus", "web", "sale"],
    "data": [
        "views/sale_order_inherit.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "realtime_order_summary/static/src/js/order_summary.js",
            "realtime_order_summary/static/src/xml/order_summary_template.xml",
        ],
    },

    "installable": True,
    "application": False,
    "auto_install": False,
}
