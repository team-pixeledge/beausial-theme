"""Writes the demo theme's header group, footer group and home page (index.json)
to match beausial.com's live layout, using stock Horizon section/block structures
plus the five ported custom sections. Run from the repo root:
    python3 tools/build_templates.py
"""
import copy, json, pathlib, subprocess

THEME = pathlib.Path(__file__).resolve().parent.parent
HEADER_NOTE = '''/*
 * ------------------------------------------------------------
 * IMPORTANT: The contents of this file are auto-generated.
 *
 * This file may be updated by the Shopify admin theme editor
 * or related systems. Please exercise caution as any changes
 * made to this file may be overwritten.
 * ------------------------------------------------------------
 */
'''
RED, INK, BLACK = '#e91b0b', '#111111', '#000000'


STOCK_COMMIT = '35ae798'  # stock Horizon 4.5.0 (files were under theme/ then) — always build from it, so re-runs give the same output


def load(rel):
    t = subprocess.run(['git', '-C', str(THEME), 'show', f'{STOCK_COMMIT}:theme/{rel}'], check=True, capture_output=True, text=True).stdout
    return json.loads(t[t.index('{'):])


def save(rel, data):
    (THEME / rel).write_text(HEADER_NOTE + json.dumps(data, indent=2) + '\n')
    print('wrote', rel)


# Shopify stores many uploads as .jpg; tools/file-names.json (from
# scripts/demo-store/file-names.mjs) maps each original name to the stored one.
_FILE_NAMES_PATH = THEME / 'tools' / 'file-names.json'
FILE_NAMES = json.loads(_FILE_NAMES_PATH.read_text()) if _FILE_NAMES_PATH.exists() else {}


def img(filename):
    return f'shopify://shop_images/{FILE_NAMES.get(filename, filename)}'


# ----------------------------------------------------------------------------- header
header_group = load('sections/header-group.json')
hdr = header_group['sections']['header_section']
hdr['settings'].update({
    'logo_position': 'left',
    'menu_position': 'center',
    'menu_row': 'top',
    'show_search': True,
    'search_position': 'right',
    'search_row': 'top',
    'show_country': False,
    'show_language': False,
    'section_width': 'full-width',
    'enable_sticky_header': 'always',
    'background_color_top': INK,
    'text_color_top': '#ffffff',
    'background_color_bottom': '#ffffff',
    'text_color_bottom': BLACK,
    'bubble_style': 'custom',
    'bubble_background_color': RED,
    'bubble_text_color': '#ffffff',
})
hdr['blocks']['header-menu']['settings'].update({
    'menu': 'main-menu',
    'type_font_primary_size': '0.875rem',
    'menu_font_style': 'regular',
    'type_font_primary_link': 'body',
    'type_case_primary_link': 'none',
    'menu_style': 'text',
    'background_color': '#ffffff',
    'text_color': BLACK,
    # mobile: scrollable menu row under the header, as on beausial.com
    'navigation_bar': True,
    'background_color_navigation_bar': '#ffffff',
    'text_color_navigation_bar': BLACK,
})
header_group['sections'] = {
    'marquee_announcement_bar_Uf6b8Y': {
        'type': 'marquee-announcement-bar',
        'blocks': {
            f'item_{i}': {'type': 'item', 'settings': {'text': f'<p>{t}</p>', 'link': ''}}
            for i, t in enumerate(['🔥 12.12. MEGA SALE', '🎁 FREE WINTER GIFT', '🏷️ UPTO 40% OFF', '🚚 FREE DELIVERY OVER Rs.2999+'])
        },
        'block_order': [f'item_{i}' for i in range(4)],
        'settings': {},
    },
    'header_section': hdr,
}
header_group['order'] = ['marquee_announcement_bar_Uf6b8Y', 'header_section']
save('sections/header-group.json', header_group)

# ----------------------------------------------------------------------------- home page
index = load('templates/index.json')
plist_base = next(s for s in index['sections'].values() if s['type'] == 'product-list')
sections, order = {}, []


def add(sid, sec):
    sections[sid] = sec
    order.append(sid)


add('shop_by_category_YFYqKj', {
    'type': 'shop-by-category',
    'blocks': {
        f'cat_{h}': {'type': 'category', 'settings': {'collection': h, 'image': img(f), 'title': t}}
        for h, f, t in [
            ('serums', 'Serum.png', 'Serums'), ('face-wash', 'Face_Wash.png', 'Face Wash'),
            ('cleansers', 'Cleansers.png', 'Cleansers'), ('sunscreen', 'Sunscreen.png', 'Sunscreen'),
            ('moisturizers', 'Moisturizers.png', 'Moisturizers'), ('korean-beauty', 'Korean_Beauty.png', 'Korean Beauty'),
            ('best-sellers', 'Best_Sellers.png', 'Best Sellers'),
            ('dermatologist-recommended', 'Dermatologist_Recommended.png', 'Dermatologist Recommended'),
        ]
    },
    'block_order': [f'cat_{h}' for h in ['serums', 'face-wash', 'cleansers', 'sunscreen', 'moisturizers', 'korean-beauty', 'best-sellers', 'dermatologist-recommended']],
    'settings': {},
})

slides = [
    ('Free_Lip_Balm_Gift_Promotional_Banner.webp', 'Free lip balm gift with your order', '/collections/all-products'),
    ('Skincare_banner_5cd996c9-e948-4e85-b5bf-9333bbd05493.webp', 'Skincare sale', '/collections/skincare'),
    ('Haircare_Banner.webp', 'Haircare sale', '/collections/haircare'),
]
add('slideshow_carousel_G7FaPK', {
    'type': 'slideshow-carousel',
    'blocks': {f'slide_{i}': {'type': 'slide', 'settings': {'image': img(f), 'alt': a, 'link': l}} for i, (f, a, l) in enumerate(slides)},
    'block_order': [f'slide_{i}' for i in range(len(slides))],
    'settings': {'label': 'Offers', 'autoplay': True, 'delay': 3},
})


def banner(sid, filename, link, alt_note):
    # Horizon "section" with one image block, like the live "blocks_*" banners.
    add(sid, {
        'type': 'section',
        'blocks': {
            'image': {
                'type': 'image',
                'name': alt_note,
                'settings': {
                    'image': img(filename), 'link': link, 'load_first': True, 'image_ratio': 'adapt', 'width': 'fill',
                    'width_mobile': 'fill', 'height': 'fit', 'border': 'none', 'border_radius': 10,
                },
                'blocks': {},
            }
        },
        'block_order': ['image'],
        'settings': {'section_width': 'page-width', 'gap': 0, 'padding-block-start': 8, 'padding-block-end': 8},
    })


banner('blocks_CpgdA6', 'BEAUSIAL_12.12_Mega_Sale_1.webp', '/collections/all-products', '12.12 Mega Sale')
banner('blocks_e4Qzei', 'Korean_Beauty_Flat_30_Off.webp', '/collections/korean-beauty', 'Korean Beauty flat 30% off')


def product_list(sid, collection, title, subtitle):
    s = copy.deepcopy(plist_base)
    hdr_blocks = s['blocks']['static-header']
    hdr_blocks['settings'].update({'horizontal_alignment': 'space-between', 'vertical_alignment': 'center'})
    title_id, button_id = hdr_blocks['block_order']
    hdr_blocks['blocks'][title_id]['settings'].update({
        'text': f'<h3><strong>{title}</strong></h3>', 'type_preset': 'custom',
        'font': 'var(--font-heading--family)', 'font_size': '1.5rem', 'case': 'uppercase', 'wrap': 'balance',
        'line_height': 'tight',
    })
    hdr_blocks['blocks']['product_description'] = {
        'type': '_product-list-text',
        'settings': {'text': f'<p>{subtitle}</p>', 'type_preset': 'custom', 'font': 'var(--font-body--family)',
                     'font_size': '0.875rem', 'case': 'none', 'wrap': 'pretty', 'line_height': 'tight'},
        'blocks': {},
    }
    hdr_blocks['blocks'][button_id]['settings'].update({'label': 'View all', 'style_class': 'button'})
    hdr_blocks['block_order'] = [title_id, 'product_description', button_id]

    card = s['blocks']['static-product-card']
    card['settings']['product_card_gap'] = 5
    gallery_id, title_block, price_id = card['block_order']
    card['blocks'][gallery_id]['settings'].update({'image_ratio': 'portrait', 'border_radius': 8})
    card['blocks'][title_block]['settings'].update({'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '1rem', 'line_height': 'tight'})
    card['blocks'][price_id]['settings'].update({'type_preset': 'custom', 'font': 'var(--font-body--family)', 'font_size': '1rem'})

    s['settings'].update({
        'collection': collection, 'layout_type': 'carousel', 'carousel_on_mobile': True,
        'max_products': 6, 'columns': 4, 'mobile_card_size': '44cqw', 'columns_gap': 10, 'gap': 20,
        'padding-block-start': 50, 'padding-block-end': 50,
    })
    add(sid, s)


product_list('product_list_fa6P9H', 'best-sellers', 'Best Sellers', 'Most-loved picks of the week')

trending = [
    ('cerave_upto_60_off_collection_at_beausial.com.jpg', 'CeraVe up to 60% off', '/collections/cerave'),
    ('the_ordinary_upto_50_off_collection_at_beausial.com.jpg', 'The Ordinary up to 50% off', '/collections/the-ordinary'),
    ('beauty_of_joseon_upto_50_off_collection_at_beausial.com..jpg', 'Beauty of Joseon up to 50% off', '/collections/beauty-of-joseon'),
    ('Neutrogena_upto_35_off_collection_at_beausial.com.jpg', 'Neutrogena up to 35% off', '/collections/neutrogena'),
    ('Axis-Y_upto_55_off_collection_at_beausial.com.jpg', 'Axis-Y up to 55% off', '/collections/axis-y'),
]
add('trending_showcase_Eg6RCb', {
    'type': 'trending-showcase',
    'blocks': {f'card_{i}': {'type': 'card', 'settings': {'image': img(f), 'alt': a, 'link': l}} for i, (f, a, l) in enumerate(trending)},
    'block_order': [f'card_{i}' for i in range(len(trending))],
    'settings': {'script': 'Trending', 'title': 'IN THE BEAUSIAL', 'display_font': 'anton_n4'},
})

product_list('product_list_8X4rky', 'cerave', 'CeraVe', 'Hot Picks of the Week')
product_list('product_list_8kqHpy', 'the-ordinary', 'The Ordinary', 'Your skincare essentials, now half the price.')

# Shop By Concern: Horizon collection list, carousel, centred uppercase heading.
add('collection_list_W7XHmC', {
    'type': 'collection-list',
    'blocks': {
        'static-collection-card': {
            'type': '_collection-card', 'static': True,
            'settings': {'horizontal_alignment': 'center', 'vertical_alignment': 'flex-start', 'placement': 'below_image', 'border': 'none', 'border_radius': 0},
            'blocks': {
                'collection-card-image': {'type': '_collection-card-image', 'static': True, 'settings': {'image_ratio': 'portrait', 'border_radius': 8}, 'blocks': {}},
                'collection-title': {'type': 'collection-title', 'settings': {
                    'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '0.75rem', 'case': 'uppercase',
                    'line_height': 'tight', 'letter_spacing': 'tight', 'wrap': 'balance', 'width': 'fit-content', 'alignment': 'center',
                    'background': True, 'background_color': '#ffffff',
                    'padding-block-start': 4, 'padding-block-end': 4, 'padding-inline-start': 8, 'padding-inline-end': 8}, 'blocks': {}},
            },
            'block_order': ['collection-title'],
        },
        'heading': {
            'type': 'text',
            'settings': {'text': '<p>Shop By Concern</p>', 'type_preset': 'custom', 'font': 'var(--font-heading--family)',
                         'font_size': '1.5rem', 'case': 'uppercase', 'line_height': 'tight', 'letter_spacing': 'tight',
                         'wrap': 'balance', 'width': 'fit-content', 'alignment': 'center'},
            'blocks': {},
        },
    },
    'block_order': ['heading'],
    'settings': {
        'collection_list': ['dry-skin', 'brightening-tone-care', 'dark-spots', 'sensitive-skin', 'acne-breakouts', 'anti-aging', 'sun-protection'],
        'layout_type': 'carousel', 'carousel_on_mobile': True, 'columns': 5, 'mobile_card_size': '44cqw',
        'columns_gap': 10, 'max_collections': 7, 'gap': 12, 'padding-block-start': 20, 'padding-block-end': 50,
    },
})

product_list('product_list_TpGhYR', 'skincare', 'Skincare', 'Glow Essentials for Every Skin.')

add('marquee_RFHz7m', {
    'type': 'marquee',
    'blocks': {'text': {'type': 'text', 'settings': {
        'text': '<p>🔥 12.12. MEGA SALE | 🎁 FREE WINTER GIFT | 🏷️ UPTO 40% OFF | 🚚 FREE DELIVERY OVER Rs.2999+</p>',
        'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '1.25rem', 'case': 'uppercase',
        'wrap': 'nowrap', 'width': 'fit-content', 'text_color': '#ffffff'}}},
    'block_order': ['text'],
    'settings': {'background_color': '#000cb4', 'padding-block-start': 10, 'padding-block-end': 10, 'gap_between_elements': 20},
})

product_list('product_list_7DNyKw', 'haircare', 'Haircare', 'Best Haircare essentials.')

reasons = [
    ('heart', 'CUSTOMER FIRST', 'Making every shopping experience easy, convenient and enjoyable.'),
    ('shield', '100% GENUINE', 'Shop confidently with authentic beauty products you can trust.'),
    ('truck', 'FREE DELIVERY', 'Enjoy free delivery on orders above Rs. 2,999.'),
    ('gift', 'A FREE GIFT', 'Get a special free gift on orders above Rs. 2,000.'),
    ('star', '2,000+ HAPPY CUSTOMERS', 'Join 2,000+ happy customers who trust BEAUSIAL.'),
]
add('why_choose_us_gxJeGU', {
    'type': 'why-choose-us',
    'blocks': {f'reason_{i}': {'type': 'reason', 'settings': {'icon': ic, 'title': t, 'text': f'<p>{x}</p>'}} for i, (ic, t, x) in enumerate(reasons)},
    'block_order': [f'reason_{i}' for i in range(len(reasons))],
    'settings': {'heading': 'WHY BEAUSIAL'},
})

index['sections'] = sections
index['order'] = order
save('templates/index.json', index)

# ----------------------------------------------------------------------------- footer
footer_group = load('sections/footer-group.json')
text = lambda html, **kw: {'type': 'text', 'settings': {'text': html, 'type_preset': 'rte', 'font': 'var(--font-body--family)', 'width': '100%', 'alignment': 'left', **kw}, 'blocks': {}}
footer_group['sections']['footer'] = {
    'type': 'footer',
    'blocks': {
        'about': {
            'type': 'group',
            'settings': {'content_direction': 'column', 'gap': 12, 'width': 'fill'},
            'blocks': {
                'logo': {'type': 'logo', 'settings': {'unit': 'pixel', 'pixel_height': 32}, 'blocks': {}},
                'about_text': text("<p><strong>Beausial</strong> is Pakistan's online store for skincare and haircare. Order easily, pay on delivery.</p>"),
                'contact_heading': text('<h3>Contact Us</h3>', type_preset='h4'),
                'contact_text': text('<p>Phone: <a href="tel:+923438153682">03438153682</a><br>WhatsApp: <a href="https://wa.me/923438153682">+923438153682</a><br>Email: <a href="mailto:contact.beausial@gmail.com">contact.beausial@gmail.com</a></p>'),
            },
            'block_order': ['logo', 'about_text', 'contact_heading', 'contact_text'],
        },
        'menu_categories': {'type': 'menu', 'settings': {'menu': 'footer', 'heading': 'CATEGORIES', 'heading_preset': 'h4', 'show_as_accordion': True}, 'blocks': {}},
        'menu_information': {'type': 'menu', 'settings': {'menu': 'footer-information', 'heading': 'INFORMATION', 'heading_preset': 'h4', 'show_as_accordion': True}, 'blocks': {}},
        'signup': {
            'type': 'group',
            'settings': {'content_direction': 'column', 'gap': 12, 'width': 'fill'},
            'blocks': {
                'signup_heading': text('<h3>Hey Beautiful, Stay Connected</h3>', type_preset='h4'),
                'signup_text': text('<p>Sign up for 5% off your first order and exclusive updates.</p>'),
                'email': {'type': 'email-signup', 'settings': {'border_radius': 8, 'style_class': 'button', 'label': 'Sign up'}, 'blocks': {}},
            },
            'block_order': ['signup_heading', 'signup_text', 'email'],
        },
    },
    'block_order': ['about', 'menu_categories', 'menu_information', 'signup'],
    'settings': {'section_width': 'page-width', 'gap': 8, 'background_color': INK, 'padding-block-start': 40, 'padding-block-end': 30},
}
util = footer_group['sections'].get('utilities')
if util:
    util['settings'].update({'background_color': INK, 'padding-block-start': 10, 'padding-block-end': 30})
    for b in util.get('blocks', {}).values():
        if b['type'] == 'social-links':
            b['settings'].update({'facebook_url': 'https://www.facebook.com/officialbeausial/', 'instagram_url': 'https://www.instagram.com/officialbeausial/'})
save('sections/footer-group.json', footer_group)

# ----------------------------------------------------------------------------- product page
product = load('templates/product.json')
main = product['sections']['main']
main['settings'].update({'desktop_media_position': 'left', 'equal_columns': False, 'gap': 32})
gallery = main['blocks']['media-gallery']['settings']
gallery.update({'media_presentation': 'carousel', 'slideshow_mobile_controls_style': 'thumbnails',
                'thumbnail_position': 'left', 'aspect_ratio': '1', 'media_fit': 'cover', 'media_radius': 8,
                'constrain_to_viewport': False, 'zoom': True})
details = main['blocks']['product-details']
details['settings'].update({'gap': 16, 'padding-block-start': 16, 'padding-block-end': 24})
db = details['blocks']

head = db['group_icgrde']
head['settings']['gap'] = 8
title = head['blocks'].pop('text_xpVMaM')
title['settings'].update({'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '2rem',
                          'line_height': 'tight', 'letter_spacing': 'tight', 'width': '100%', 'padding-block-start': 2})
head['blocks'] = {
    'text_xrnftG': title,
    'sale_badge_3AFF6R': {'type': 'sale-badge', 'settings': {'accent': RED, 'price_size': 25, 'compare_size': 18, 'bounce': True}, 'blocks': {}},
}
head['block_order'] = ['text_xrnftG', 'sale_badge_3AFF6R']

db['divider_VJhene']['settings'].update({'thickness': 2, 'corner_radius': 'rounded', 'divider_color': BLACK, 'width_percent': 90})
bb = db['buy_buttons_eYQEYi']
bb['settings'].update({'stacking': True, 'show_pickup_availability': False})  # Buy it now on its own row, as live
bb['blocks']['add-to-cart']['settings'] = {'style_class': 'button-custom', 'custom_button_background': BLACK,
                                           'custom_button_text': '#ffffff', 'custom_button_border': BLACK}


def trust_item(key, icon, label):
    return key, {
        'type': 'group',
        'settings': {'content_direction': 'column', 'vertical_on_mobile': True, 'horizontal_alignment_flex_direction_column': 'center',
                     'vertical_alignment_flex_direction_column': 'center', 'gap': 4, 'width': 'fill', 'width_mobile': 'fill', 'height': 'fit'},
        'blocks': {
            f'{key}_icon': {'type': 'icon', 'settings': {'icon': icon, 'width': 40}, 'blocks': {}},
            f'{key}_text': {'type': 'text', 'settings': {'text': f'<p>{label}</p>', 'type_preset': 'custom', 'font': 'var(--font-body--family)',
                                                          'font_size': '0.75rem', 'line_height': 'tight', 'alignment': 'center', 'width': 'fit-content'}, 'blocks': {}},
        },
        'block_order': [f'{key}_icon', f'{key}_text'],
    }


trust = dict([trust_item('icon_b4EWnz', 'truck', 'Free Delivery'), trust_item('icon_3GUJ8P', 'check_box', '100% Authentic'),
              trust_item('icon_E3pD4W', 'whatsapp', 'Quick response'), trust_item('icon_KdBG6r', 'lock', 'Secure payment')])
db['group_QeD6Lh'] = {
    'type': 'group',
    'settings': {'content_direction': 'row', 'vertical_on_mobile': False, 'horizontal_alignment': 'center', 'vertical_alignment': 'center',
                 'gap': 4, 'width': 'fill', 'width_mobile': 'fill', 'height': 'fit', 'border': 'solid', 'border_width': 1,
                 'border_opacity': 100, 'border_radius': 10,
                 'padding-block-start': 10, 'padding-block-end': 10, 'padding-inline-start': 10, 'padding-inline-end': 10},
    'blocks': trust,
    'block_order': list(trust),
}
db['image_yUmgFy'] = {'type': 'image', 'settings': {'image': img('Get_5_OFF_c370a82a-d4e0-4b02-87c8-9c3f219f8cc2.jpg'), 'image_ratio': 'adapt',
                                                     'width': 'fill', 'width_mobile': 'fill', 'height': 'fit', 'border_radius': 8,
                                                     'link': '/pages/contact'}, 'blocks': {}}
db.pop('variant_picker_R3rGDr', None)  # live products are single-variant; the live page has no picker
details['block_order'] = ['group_icgrde', 'divider_VJhene', 'buy_buttons_eYQEYi', 'group_QeD6Lh', 'image_yUmgFy', 'text_aEtTtq']

faqs = [
    ('How to place an order?', '<ul><li>Browse Products: Explore our website and click on items for details.</li><li>Add to Cart: Click “Add to Cart” for the products you want.</li><li>Review Cart: Check your selected items and total.</li><li>Checkout: Enter shipping and contact details.</li><li>Payment: Choose a payment method (COD).</li><li>Place Order: Confirm and place your order.</li></ul>'),
    ('Do you offer delivery across Pakistan?', '<p>Yes. We deliver nationwide. Orders are usually processed within 24 hours and delivered within 2–4 working days, depending on your location.</p>'),
    ('What payment methods do you accept?', '<p>Currently, we offer Cash on Delivery (COD). More payment options are coming soon.</p>'),
    ('Are your products 100% authentic?', '<p>Yes. We sell 100% original products sourced from trusted and verified suppliers.</p>'),
    ('How can I contact Beausial?', '<p>You can contact our support team via <strong>WhatsApp: </strong><strong>+92 3438153682</strong></p>'),
]
rows = {f'row_{i}': {'type': '_accordion-row', 'settings': {'heading': q, 'open_by_default': False},
                     'blocks': {f'row_{i}_text': {'type': 'text', 'settings': {'text': a, 'type_preset': 'rte', 'width': '100%'}, 'blocks': {}}},
                     'block_order': [f'row_{i}_text']} for i, (q, a) in enumerate(faqs)}
product_sections = {
    'main': main,
    'section_BbejPg': {
        'type': 'section',
        'blocks': {
            'faq_heading': {'type': 'text', 'settings': {'text': '<h2>STORE FAQs</h2>', 'type_preset': 'custom', 'font': 'var(--font-heading--family)',
                                                          'font_size': '2rem', 'line_height': 'tight', 'width': '100%'}, 'blocks': {}},
            'faq': {'type': 'accordion', 'settings': {'icon': 'caret', 'dividers': True, 'type_preset': 'h3'}, 'blocks': rows, 'block_order': list(rows)},
        },
        'block_order': ['faq_heading', 'faq'],
        'settings': {'content_direction': 'column', 'gap': 16, 'section_width': 'page-width', 'padding-block-start': 20, 'padding-block-end': 20},
    },
    'marquee_dpA6PB': {
        'type': 'marquee',
        'blocks': {f'm_{i}': {'type': 'text', 'settings': {'text': f'<p>{t}</p>', 'type_preset': 'custom', 'font': 'var(--font-body--family)',
                                                          'font_size': '1.25rem', 'wrap': 'nowrap', 'width': 'fit-content', 'text_color': '#ffffff'}}
                   for i, t in enumerate(['2000+ Happy Customers', 'Flat 50% OFF', 'Free Delivery Available', '100% Authentic Products'])},
        'block_order': [f'm_{i}' for i in range(4)],
        'settings': {'background_color': '#cb1f12', 'padding-block-start': 10, 'padding-block-end': 10, 'gap_between_elements': 35},
    },
}
recs = product['sections']['product_recommendations_qggXJq']
for b in recs.get('blocks', {}).values():
    if b.get('type') in ('text', '_product-list-text') or 'text' in b.get('settings', {}):
        if 'text' in b['settings']:
            b['settings'].update({'text': '<h3>You may also like&nbsp;</h3>'})
recs['settings'].update({'columns': 6, 'mobile_columns': '2', 'max_products': 6})
product_sections['product_recommendations_qggXJq'] = recs
product['sections'] = product_sections
product['order'] = ['main', 'section_BbejPg', 'marquee_dpA6PB', 'product_recommendations_qggXJq']
save('templates/product.json', product)

# ----------------------------------------------------------------------------- collection page
collection = load('templates/collection.json')
title_sec = collection['sections']['section']
title_sec['settings'].update({'gap': 4, 'padding-block-start': 10, 'padding-block-end': 15, 'background_color': '#fff9ec'})  # cream, as live
for b in title_sec['blocks'].values():
    if 'collection.title' in b['settings'].get('text', ''):
        b['settings'].update({'font': 'var(--font-heading--family)'})
grid = collection['sections']['main']
grid['blocks']['filters']['settings']['filter_style'] = 'horizontal'
grid['settings']['background_color'] = '#fff9ec'
card = grid['blocks']['product-card']
card['blocks']['card-gallery']['settings'].update({'image_ratio': 'portrait', 'border_radius': 8})
for b in card['blocks'].values():
    if b['type'] == 'product-title':
        b['settings'].update({'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '1rem', 'line_height': 'tight'})
    if b['type'] == 'price':
        b['settings'].update({'type_preset': 'custom', 'font': 'var(--font-body--family)', 'font_size': '1rem'})
save('templates/collection.json', collection)

# ----------------------------------------------------------------------------- search, cart, footer details
CREAM = '#fff9ec'


def section_setting_ids(section_type):
    t = (THEME / 'sections' / f'{section_type}.liquid').read_text()
    return {x['id'] for x in json.loads(t[t.index('{% schema %}') + 12:t.index('{% endschema %}')]).get('settings', []) if 'id' in x}


def cream(sec):
    if 'background_color' in section_setting_ids(sec['type']):
        sec['settings']['background_color'] = CREAM


def style_cards(card):
    """Product cards like the live collection grid: portrait, 8px corners, 1rem title/price."""
    for b in card['blocks'].values():
        if b['type'] == '_product-card-gallery':
            b['settings'].update({'image_ratio': 'portrait', 'border_radius': 8})
        elif b['type'] == 'product-title':
            b['settings'].update({'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '1rem', 'line_height': 'tight'})
        elif b['type'] == 'price':
            b['settings'].update({'type_preset': 'custom', 'font': 'var(--font-body--family)', 'font_size': '1rem'})


search = load('templates/search.json')
for sec in search['sections'].values():
    cream(sec)
search['sections']['search']['blocks']['heading']['settings'].update({
    'text': '<h1>Search results</h1>', 'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '1.5rem',
    'case': 'uppercase', 'alignment': 'center'})
style_cards(search['sections']['main']['blocks']['product-card'])
save('templates/search.json', search)

cart = load('templates/cart.json')
cream(cart['sections']['cart-section'])
recs_cart = cart['sections']['product_list_NNFgcy']
cream(recs_cart)
hdr_c = recs_cart['blocks']['static-header']
for b in hdr_c['blocks'].values():
    if b['type'] == '_product-list-text':
        b['settings'].update({'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '1.5rem', 'line_height': 'tight'})
    if b['type'] == '_product-list-button':
        b['settings'].update({'style_class': 'button'})
hdr_c['settings'].update({'horizontal_alignment': 'space-between', 'vertical_alignment': 'center'})
style_cards(recs_cart['blocks']['static-product-card'])
recs_cart['settings'].update({'layout_type': 'carousel', 'carousel_on_mobile': True, 'max_products': 8, 'columns': 4, 'mobile_card_size': '44cqw', 'columns_gap': 10})
save('templates/cart.json', cart)

# Footer headings as on the live site: big uppercase heading font, + icons.
footer_group = json.loads((THEME / 'sections/footer-group.json').read_text().split('*/', 1)[1])
fb = footer_group['sections']['footer']['blocks']
for key in ('menu_categories', 'menu_information'):
    fb[key]['settings'].update({'heading_preset': 'h2', 'accordion_icon': 'plus', 'accordion_dividers': True})
heading_style = {'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '1.5rem', 'case': 'uppercase', 'line_height': 'tight'}
fb['about']['blocks']['contact_heading']['settings'].update({'type_preset': 'custom', 'font': 'var(--font-heading--family)', 'font_size': '1.125rem', 'line_height': 'tight'})
fb['about']['blocks']['contact_text']['settings']['text'] = fb['about']['blocks']['contact_text']['settings']['text'].replace('Phone:', '<strong>Phone:</strong>').replace('WhatsApp:', '<strong>WhatsApp:</strong>').replace('Email:', '<strong>Email:</strong>')
fb['signup']['blocks']['signup_heading']['settings'].update(heading_style)
save('sections/footer-group.json', footer_group)

# ----------------------------------------------------------------------------- theme comparison page
# Figures: Google Lighthouse 12.8.2, median of 3 runs per page, 2 Dec 2026 (scratchpad lh3).
def blk(type_, **settings):
    return {'type': type_, 'settings': settings}


cmp_blocks = [
    ('h_speed', blk('heading', kicker='01 · Speed score', title='Faster where shoppers are: on the phone',
                    text='<p>Google scores page speed out of 100. 90 and above is "good", the range GTmetrix grades A.</p>')),
    ('g_m_home', blk('gauge', label='Home page · phone', live_score=69, new_score=90)),
    ('g_m_pdp', blk('gauge', label='Product page · phone', live_score=76, new_score=92)),
    ('g_d_home', blk('gauge', label='Home page · desktop', live_score=81, new_score=96)),
    ('g_d_pdp', blk('gauge', label='Product page · desktop', live_score=99, new_score=98)),
    ('h_time', blk('heading', kicker='02 · Loading', title='The sale banner shows 6 seconds sooner',
                   text='<p>On a phone, the live home page shows its first content quickly, then keeps shoppers waiting for the main banner. The proposed theme loads the banners that are on the first screen first.</p>')),
    ('t_home', blk('timeline', label='Home page on a phone', axis=10, live_first=2.3, live_main=9.0, new_first=2.5, new_main=2.9)),
    ('t_pdp', blk('timeline', label='Product page on a phone', axis=10, live_first=2.5, live_main=5.0, new_first=2.2, new_main=3.0)),
    ('h_hood', blk('heading', kicker='03 · Under the hood', title='Lighter pages, no freezing')),
    ('m_lcp_home', blk('metric', label='Main banner appears (home, phone)', help='The moment the biggest image on the first screen is shown.',
                       live_value=9.0, new_value=2.9, unit=' s', lower_is_better=True)),
    ('m_lcp_pdp', blk('metric', label='Product photo appears (product page, phone)', live_value=5.0, new_value=3.0, unit=' s', lower_is_better=True)),
    ('m_tbt', blk('metric', label='Time the page is frozen (home, phone)', help='While scripts run, taps and scrolls are ignored.',
                  live_value=125, new_value=6, unit=' ms', lower_is_better=True)),
    ('m_dom', blk('metric', label='Page elements the phone has to build (home)', help='Product cards now carry 2 photos (main + hover) instead of up to 6.',
                  live_value=4481, new_value=3342, unit='', lower_is_better=True)),
    ('m_kb', blk('metric', label='Product page download size (phone)', help='Buy it now no longer loads Shopify\'s wallet script; the sign-in script loads only when the account icon is tapped.', live_value=3493, new_value=2047, unit=' KB', lower_is_better=True)),
    ('h_look', blk('heading', kicker='04 · Design', title='Same Beausial look, line for line',
                   text='<p>Drag the slider: the proposed theme keeps every section, colour, font, banner and menu.</p>')),
    ('s_home', blk('slider', live_image=img('tc-live-home.jpg'), new_image=img('tc-new-home.jpg'), live_alt='Live home page on a phone',
                   new_alt='Proposed home page on a phone', caption='Home page, first screen on a phone')),
    ('s_pdp', blk('slider', live_image=img('tc-live-product.jpg'), new_image=img('tc-new-product.jpg'), live_alt='Live product page on a phone',
                  new_alt='Proposed product page on a phone', caption='Product page, first screen on a phone')),
    ('h_why', blk('heading', kicker='05 · Why switch', title='Why use the proposed theme',
                  text='<p>Nothing your customers know changes. What changes is how fast they see it, and how safely the store can be updated.</p>')),
    ('c_why', blk('checklist', same_title='Stays the same',
                  same_items='<ul><li>Design, colours (#E91B0B red), fonts and logo</li><li>All home sections: category circles, banners, Trending, Shop by Concern, Why Beausial</li><li>Product page: % OFF price, trust icons, 5% banner, FAQs</li><li>Menus, footer, collections, search and cart pages</li><li>Your apps: Judge.me reviews, Foxr side cart, WhatsApp button</li><li>Products, prices, checkout and Cash on Delivery</li></ul>',
                  better_title='Improved',
                  better_items='<ul><li>Main banner on phones 9.0 s → 2.9 s: more shoppers see the sale before leaving</li><li>Phone speed score 69 → 90 (home), 76 → 92 (product)</li><li>Page no longer freezes while loading (125 ms → 6 ms)</li><li>Lighter pages: the product page downloads about 1.4 MB less (3.5 MB → 2.0 MB)</li><li>Same red Buy it now, straight to checkout, without Shopify\'s 85 KB wallet script; sign-in loads only when the account icon is tapped</li><li>No extra Google Fonts download: category labels use the theme font</li><li>One clean theme kept in GitHub: every change recorded and reversible (live theme is "Copy of Copy of Horizon")</li><li>Banners, links and texts of the custom sections editable in the theme editor</li></ul>')),
    ('n_method', blk('note', text='<p><strong>How this was measured:</strong> Google Lighthouse 12.8 on 2 Dec 2026, median of 3 runs per page (phone: Google\'s slow-4G mobile test; desktop: Google\'s desktop test). Product page on a phone: 3 Dec 2026, median of 5 rounds, live and proposed tested alternately. Live = beausial.com, proposed = the same products and content on the demo store.</p><p><strong>Please note:</strong> the demo store does not have the three apps installed yet (Judge.me, Foxr cart drawer, WhatsApp button); the live site does. We will re-measure once they are installed. The demo store is password-protected, which makes its server slightly slower than the live one. The home page download size is about the same on both (3.1–3.3 MB), much of it Shopify\'s own checkout preloading.</p>')),
]
compare = {
    'sections': {
        'main': {
            'type': 'theme-comparison',
            'blocks': {k: v for k, v in cmp_blocks},
            'block_order': [k for k, _ in cmp_blocks],
            'settings': {
                'eyebrow': 'Beausial · theme proposal',
                'title': 'Live theme vs proposed theme',
                'intro': '<p>The same Beausial store, rebuilt on a lighter set-up of your Horizon theme. Here is what changes for your shoppers, measured, side by side.</p>',
                'live_label': 'Live theme', 'new_label': 'Proposed theme',
            },
        },
    },
    'order': ['main'],
}
save('templates/page.compare.json', compare)
