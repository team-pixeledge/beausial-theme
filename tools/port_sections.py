"""Usage: python3 tools/port_sections.py tools/live-src sections

Builds the five custom Beausial sections from the live site's rendered CSS/JS
(saved under tools/live-src/) so the demo theme looks and behaves the same.
The section id in their CSS/JS is swapped for {{ section.id }}; markup is Liquid."""
import re, sys, pathlib
SRC = pathlib.Path(sys.argv[1]); OUT = pathlib.Path(sys.argv[2])

def scoped(text, live_id):
    return text.replace(live_id, '{{ section.id }}')

def strip_fontfaces(css):
    css = re.sub(r"@import url\('https://fonts\.googleapis\.com[^)]*\);", '', css)
    return re.sub(r'@font-face\s*\{[^}]*\}', '', css)

def read(name): return (SRC / name).read_text()

def write(name, markup, css, js, schema):
    body = markup.strip() + '\n\n<style>\n' + css.strip() + '\n</style>\n'
    if js.strip():
        # defer: run after the HTML is parsed, so the header doesn't stall the parser
        # after parsing on a normal page load; straight away when the theme editor re-renders it
        body += "\n<script>\n(function (run) { if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', run); else run(); })(function () {\n" + js.strip() + "\n});\n</script>\n"
    body += '\n{% schema %}\n' + schema.strip() + '\n{% endschema %}\n'
    (OUT / name).write_text(body)
    print('wrote', name, len(body))

# ---------- announcement bar ----------
AB = 'sections--28746906468580__marquee_announcement_bar_Uf6b8Y'
ab_css = strip_fontfaces(read('ab.css')) + '\n' + read('c_ab.css')
ab_css = scoped(ab_css, AB).replace('Urbanist, sans-serif', 'var(--font-accent--family)')
ab_js = scoped(read('ab.js'), AB)
ab_markup = '''{%- liquid
  assign items = section.blocks | where: 'type', 'item'
-%}
<div
  id="announcement-bar-{{ section.id }}"
  class="announcement-bar"
  data-section-id="{{ section.id }}"
  data-mode="marquee"
  data-autoplay="true"
  data-autoplay-speed="1000"
  data-slide-speed="300"
  data-dismiss-key="ab-closed-{{ section.id }}"
  data-dismiss-mode="session"
  aria-label="Announcements"
  role="region"
>
  <div class="ab__track">
    <div class="ab__marquee-wrapper">
      <div class="ab__marquee-track" data-marquee>
        {%- for pass in (1..2) -%}
          {%- for block in items -%}
            {%- if block.settings.link != blank -%}<a href="{{ block.settings.link }}" class="ab__marquee-item" {{ block.shopify_attributes }}{% if pass == 2 %} aria-hidden="true" tabindex="-1"{% endif %}>{%- else -%}<span class="ab__marquee-item" {{ block.shopify_attributes }}{% if pass == 2 %} aria-hidden="true"{% endif %}>{%- endif -%}
              <span class="ab__text">{{ block.settings.text }}</span>
              {%- unless pass == 2 and forloop.last -%}<span class="ab__separator" aria-hidden="true">|</span>{%- endunless -%}
            {%- if block.settings.link != blank -%}</a>{%- else -%}</span>{%- endif -%}
          {%- endfor -%}
        {%- endfor -%}
      </div>
    </div>
  </div>
</div>'''
ab_schema = '''{
  "name": "Marquee announcement bar",
  "tag": "div",
  "class": "announcement-bar-section",
  "enabled_on": { "groups": ["header"] },
  "blocks": [
    {
      "type": "item",
      "name": "Announcement",
      "settings": [
        { "type": "richtext", "id": "text", "label": "Text", "default": "<p>FREE DELIVERY OVER Rs.2999+</p>" },
        { "type": "url", "id": "link", "label": "Link" }
      ]
    }
  ],
  "presets": [{ "name": "Marquee announcement bar" }]
}'''
write('marquee-announcement-bar.liquid', ab_markup, ab_css, ab_js, ab_schema)

# ---------- shop by category (circles) ----------
CAT = 'template--28746912432356__shop_by_category_YFYqKj'
cat_css = scoped(strip_fontfaces(read('cat.css')), CAT).replace("'Manrope', sans-serif", 'var(--font-body--family)')
cat_markup = '''<section id="category-section-{{ section.id }}" class="simple-category-section">
  <div class="simple-category-container">
    <div class="simple-category-scroll mobile-layout-carousel">
      {%- for block in section.blocks -%}
        {%- assign c = block.settings.collection -%}
        <a href="{{ c.url | default: '#' }}" class="simple-category-card" {{ block.shopify_attributes }}>
          <div class="simple-category-image-box">
            <div class="simple-category-image-gap">
              <div class="simple-category-image-clip">
                {%- assign img = block.settings.image | default: c.featured_image -%}
                {%- if img -%}
                  {{ img | image_url: width: 300 | image_tag: widths: '120, 200, 300', sizes: '(max-width: 749px) 20vw, (max-width: 1199px) 16.7vw, 11.5vw', alt: block.settings.title, class: 'simple-category-image', loading: 'eager', fetchpriority: 'low' }}
                {%- else -%}
                  <div class="simple-category-placeholder">{{ 'collection-1' | placeholder_svg_tag }}</div>
                {%- endif -%}
              </div>
            </div>
          </div>
          <div class="simple-category-name">{{ block.settings.title | default: c.title }}</div>
        </a>
      {%- endfor -%}
    </div>
  </div>
</section>'''
cat_schema = '''{
  "name": "Shop by category",
  "class": "simple-category-shopify-section",
  "blocks": [
    {
      "type": "category",
      "name": "Category",
      "settings": [
        { "type": "collection", "id": "collection", "label": "Collection" },
        { "type": "image_picker", "id": "image", "label": "Image" },
        { "type": "text", "id": "title", "label": "Title" }
      ]
    }
  ],
  "presets": [{ "name": "Shop by category" }]
}'''
write('shop-by-category.liquid', cat_markup, cat_css, '', cat_schema)

# ---------- slideshow carousel ----------
CS = 'template--28746912432356__slideshow_carousel_G7FaPK'
cs_css = scoped(read('cs.css'), CS)
cs_js = scoped(read('cs.js'), CS)
cs_markup = '''<section
  id="cs-{{ section.id }}"
  class="cs"
  aria-roledescription="carousel"
  aria-label="{{ section.settings.label | escape }}"
  data-loop="true"
  data-autoplay="{{ section.settings.autoplay }}"
  data-delay="{{ section.settings.delay | times: 1000 }}"
  data-hover="true"
  data-drag="true"
>
  <div class="cs__stage">
    <div class="cs__track" tabindex="0" aria-label="{{ section.settings.label | escape }}">
      {%- for block in section.blocks -%}
        <div
          class="cs__slide"
          role="group"
          aria-roledescription="slide"
          aria-label="{{ forloop.index }} / {{ forloop.length }}"
          style="--tc:#ffffff;--bc:#ffffff;--btc:#111111;--oc:#000000;--oo:0.0;--jc:flex-start;--ai:center;--ta:left;--hs:36px;--hsm:20px;--ss:16px;--cw:60%;--cp:32px;--cpm:14px;"
          {{ block.shopify_attributes }}
        >
          {%- if block.settings.image -%}
            <picture>
              {%- if block.settings.image_mobile -%}
                <source media="(max-width: 749px)" srcset="{{ block.settings.image_mobile | image_url: width: 750 }} 750w, {{ block.settings.image_mobile | image_url: width: 1100 }} 1100w" sizes="91vw">
              {%- endif -%}
              {%- if forloop.first -%}
                {{ block.settings.image | image_url: width: 1600 | image_tag: widths: '600, 800, 1100, 1400, 1600', sizes: '(min-width: 750px) 67vw, 91vw', class: 'cs__img', alt: block.settings.alt, loading: 'eager', fetchpriority: 'high', decoding: 'async', draggable: 'false' }}
              {%- else -%}
                {{ block.settings.image | image_url: width: 1600 | image_tag: widths: '600, 800, 1100, 1400, 1600', sizes: '(min-width: 750px) 67vw, 91vw', class: 'cs__img', alt: block.settings.alt, loading: 'lazy', decoding: 'async', draggable: 'false' }}
              {%- endif -%}
            </picture>
          {%- else -%}
            {{ 'hero-apparel-1' | placeholder_svg_tag: 'cs__img' }}
          {%- endif -%}
          <div class="cs__overlay"></div>
          {%- if block.settings.link != blank -%}
            <a class="cs__link" href="{{ block.settings.link }}" aria-label="{{ block.settings.alt | default: 'Slide' | escape }}" draggable="false"></a>
          {%- endif -%}
        </div>
      {%- endfor -%}
    </div>
    {%- if section.blocks.size > 1 -%}
      <div class="cs__dots cs__dots--overlay" role="group" aria-label="Slide navigation">
        {%- for block in section.blocks -%}
          <button type="button" class="cs__dot{% if forloop.first %} is-active{% endif %}" data-index="{{ forloop.index0 }}" aria-label="Go to slide {{ forloop.index }}"></button>
        {%- endfor -%}
      </div>
    {%- endif -%}
  </div>
</section>'''
cs_schema = '''{
  "name": "Slideshow carousel",
  "class": "cs-section",
  "settings": [
    { "type": "text", "id": "label", "label": "Carousel label (screen readers)", "default": "Offers" },
    { "type": "checkbox", "id": "autoplay", "label": "Autoplay", "default": true },
    { "type": "range", "id": "delay", "label": "Seconds per slide", "min": 2, "max": 10, "step": 1, "default": 3 }
  ],
  "blocks": [
    {
      "type": "slide",
      "name": "Slide",
      "settings": [
        { "type": "image_picker", "id": "image", "label": "Image" },
        { "type": "image_picker", "id": "image_mobile", "label": "Mobile image (optional)" },
        { "type": "text", "id": "alt", "label": "Image description", "info": "Read by screen readers and search engines, e.g. \\"Skincare sale\\"" },
        { "type": "url", "id": "link", "label": "Link" }
      ]
    }
  ],
  "presets": [{ "name": "Slideshow carousel" }]
}'''
write('slideshow-carousel.liquid', cs_markup, cs_css, cs_js, cs_schema)

# ---------- trending showcase ----------
TA = 'template--28746912432356__trending_showcase_Eg6RCb'
ta_css = read('c_ta.css') + '\n' + strip_fontfaces(read('ta.css'))
ta_css = scoped(ta_css, TA)
# their editor left an invalid label background ("Liquid error ... Alpha must be a float"); labels are off, so drop it
ta_css = re.sub(r'background: Liquid error[^;]*;', '', ta_css)
ta_css = ta_css.replace('Anton, sans-serif', 'var(--ta-display-font)').replace('Poppins, sans-serif', 'var(--font-subheading--family)')
ta_js = scoped(read('ta.js'), TA)
ta_markup = '''{%- assign display_font = section.settings.display_font -%}
<style>
  {{ display_font | font_face: font_display: 'swap' }}
  #ta-{{ section.id }} { --ta-display-font: {{ display_font.family }}, {{ display_font.fallback_families }}; }
</style>
<div
  id="ta-{{ section.id }}"
  class="ta ta--full ta--entrance ta--zoom ta--shine"
  data-autoplay="true"
  data-speed="3"
  data-pause-hover="true"
  data-swipe="true"
  data-gap-d="14"
  data-gap-m="12"
  data-scale="80"
  data-side-opacity="100"
  data-vis-d="2"
  data-vis-m="2"
  data-align="center"
  data-side-click="link"
>
  <div class="ta__bg"><div class="ta__grid"></div></div>
  <div class="ta__inner">
    <div class="ta__head">
      <h2 class="ta__h">
        <span class="ta__script">{{ section.settings.script }}</span>
        <span class="ta__title">{{ section.settings.title }}</span>
      </h2>
    </div>
    <div class="ta__stage-wrap">
      <div class="ta__stage" role="region" aria-roledescription="carousel" aria-label="{{ section.settings.title | escape }}">
        {%- for block in section.blocks -%}
          <a href="{{ block.settings.link | default: '#' }}" class="ta__card ta__card--auto" draggable="false" aria-label="{{ block.settings.alt | escape }}" {{ block.shopify_attributes }}>
            {%- if block.settings.image -%}
              {%- assign ta_loading = 'lazy' -%}
              {%- if forloop.index <= 3 -%}{%- assign ta_loading = 'eager' -%}{%- endif -%}
              {{ block.settings.image | image_url: width: 800 | image_tag: widths: '300, 450, 600, 800', sizes: '(max-width: 749px) 60vw, 300px', class: 'ta__img', alt: block.settings.alt, loading: ta_loading, draggable: 'false' }}
            {%- else -%}
              {{ 'collection-2' | placeholder_svg_tag: 'ta__img' }}
            {%- endif -%}
          </a>
        {%- endfor -%}
      </div>
    </div>
  </div>
</div>'''
ta_schema = '''{
  "name": "Trending showcase",
  "class": "section-trending-showcase",
  "settings": [
    { "type": "text", "id": "script", "label": "Small heading", "default": "Trending" },
    { "type": "text", "id": "title", "label": "Heading", "default": "IN THE BEAUSIAL" },
    { "type": "font_picker", "id": "display_font", "label": "Heading font", "default": "anton_n4" }
  ],
  "blocks": [
    {
      "type": "card",
      "name": "Card",
      "settings": [
        { "type": "image_picker", "id": "image", "label": "Image" },
        { "type": "text", "id": "alt", "label": "Image description" },
        { "type": "url", "id": "link", "label": "Link" }
      ]
    }
  ],
  "presets": [{ "name": "Trending showcase" }]
}'''
write('trending-showcase.liquid', ta_markup, ta_css, ta_js, ta_schema)

# ---------- why choose us ----------
WCU = 'template--28746912432356__why_choose_us_gxJeGU'
wcu_css = scoped(read('wcu.css'), WCU)
wcu_markup = '''<div class="wcu-{{ section.id }}">
  <div class="wcu__grid">
    <div class="wcu__full">
      <h2 class="wcu__heading is-upper" style="--hs-d:44px;--hs-m:25px;--ha:center;--hlh:0.8;--hls:-0.5px;--hf:inherit;--hw:700;">
        {{ section.settings.heading }}
      </h2>
    </div>
    {%- for block in section.blocks -%}
      <div class="wcu__card" style="--is:60px;--ibg:#e0e0e0;--ic:#000000;" {{ block.shopify_attributes }}>
        <div class="wcu__icon" aria-hidden="true">
          {%- case block.settings.icon -%}
            {%- when 'heart' -%}<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 21s-8-5.5-8-11a4.5 4.5 0 018-2.8A4.5 4.5 0 0120 10c0 5.5-8 11-8 11z"/></svg>
            {%- when 'shield' -%}<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6l8-3z"/><path d="M8.5 12l2.5 2.5L16 9.5"/></svg>
            {%- when 'truck' -%}<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M2 6h11v10H2zM13 10h4l3 3v3h-7z"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/></svg>
            {%- when 'gift' -%}<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="8" width="18" height="4"/><path d="M5 12v9h14v-9M12 8v13M12 8S10 3 8 4.5 9 8 12 8zm0 0s2-5 4-3.5S15 8 12 8z"/></svg>
            {%- else -%}<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/></svg>
          {%- endcase -%}
        </div>
        <div class="wcu__body">
          <h3 class="wcu__title">{{ block.settings.title }}</h3>
          <div class="wcu__text">{{ block.settings.text }}</div>
        </div>
      </div>
    {%- endfor -%}
  </div>
</div>'''
wcu_schema = '''{
  "name": "Why choose us",
  "class": "section",
  "settings": [
    { "type": "text", "id": "heading", "label": "Heading", "default": "WHY BEAUSIAL" }
  ],
  "blocks": [
    {
      "type": "reason",
      "name": "Reason",
      "settings": [
        {
          "type": "select", "id": "icon", "label": "Icon", "default": "star",
          "options": [
            { "value": "heart", "label": "Heart" },
            { "value": "shield", "label": "Shield (genuine)" },
            { "value": "truck", "label": "Delivery" },
            { "value": "gift", "label": "Gift" },
            { "value": "star", "label": "Star" }
          ]
        },
        { "type": "text", "id": "title", "label": "Title" },
        { "type": "richtext", "id": "text", "label": "Text" }
      ]
    }
  ],
  "presets": [{ "name": "Why choose us" }]
}'''
write('why-choose-us.liquid', wcu_markup, wcu_css, '', wcu_schema)
