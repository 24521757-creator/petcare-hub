{
    'name': 'PetCare Hub - Phiếu giao hàng',
    'version': '19.0.1.0.0',
    'author': 'PetCare Hub',
    'license': 'LGPL-3',
    'depends': ['stock_delivery', 'petcare_quotation'],
    'data': ['views/stock_reports.xml'],
    'assets': {
        'web.report_assets_common': [
            'petcare_delivery_report/static/src/css/report_fonts.css',
        ],
    },
    'installable': True,
}
