<?php
/**
 * Social Imprints — SEO Fixes
 * Add ALL of these as ONE snippet in WPCode/Code Snippets plugin
 * Set to "Run Everywhere"
 */

// =============================================================
// 1. Output meta description from ACF field for /lp/ pages
//    (Fixes CRITICAL: missing meta descriptions)
// =============================================================
add_action('wp_head', function () {
    if (!is_page()) return;

    $page_id = get_the_ID();
    if (!_si_is_lp_page($page_id)) return;

    $description = get_field('meta_description', $page_id);
    if ($description) {
        echo '<meta name="description" content="' . esc_attr($description) . '" />' . "\n";
    }

    $title = get_field('meta_title', $page_id);
    if ($title) {
        echo '<meta property="og:title" content="' . esc_attr($title) . '" />' . "\n";
        echo '<meta property="og:description" content="' . esc_attr($description) . '" />' . "\n";
        echo '<meta property="og:type" content="website" />' . "\n";
        echo '<meta property="og:url" content="' . esc_url(get_permalink($page_id)) . '" />' . "\n";
        echo '<meta property="og:site_name" content="Social Imprints" />' . "\n";
        echo '<meta name="twitter:card" content="summary_large_image" />' . "\n";
        echo '<meta name="twitter:title" content="' . esc_attr($title) . '" />' . "\n";
        echo '<meta name="twitter:description" content="' . esc_attr($description) . '" />' . "\n";
    }
}, 1);

// =============================================================
// 2. Override <title> tag from ACF field for /lp/ pages
// =============================================================
add_filter('pre_get_document_title', function ($title) {
    if (!is_page()) return $title;

    $page_id = get_the_ID();
    if (!_si_is_lp_page($page_id)) return $title;

    $custom_title = get_field('meta_title', $page_id);
    if ($custom_title) {
        return $custom_title;
    }

    return $title;
}, 999);

// Also override Yoast's title filter
add_filter('wpseo_title', function ($title) {
    if (!is_page()) return $title;

    $page_id = get_the_ID();
    if (!_si_is_lp_page($page_id)) return $title;

    $custom_title = get_field('meta_title', $page_id);
    return $custom_title ?: $title;
}, 999);

// Override Yoast's meta description
add_filter('wpseo_metadesc', function ($desc) {
    if (!is_page()) return $desc;

    $page_id = get_the_ID();
    if (!_si_is_lp_page($page_id)) return $desc;

    $custom_desc = get_field('meta_description', $page_id);
    return $custom_desc ?: $desc;
}, 999);

// Override Yoast's OG title and description
add_filter('wpseo_opengraph_title', function ($title) {
    if (!is_page()) return $title;
    $page_id = get_the_ID();
    if (!_si_is_lp_page($page_id)) return $title;
    $custom = get_field('meta_title', $page_id);
    return $custom ?: $title;
}, 999);

add_filter('wpseo_opengraph_desc', function ($desc) {
    if (!is_page()) return $desc;
    $page_id = get_the_ID();
    if (!_si_is_lp_page($page_id)) return $desc;
    $custom = get_field('meta_description', $page_id);
    return $custom ?: $desc;
}, 999);

// =============================================================
// 3. Add breadcrumb schema for /lp/ pages
// =============================================================
add_action('wp_head', function () {
    if (!is_page()) return;

    $page_id = get_the_ID();
    if (!_si_is_lp_page($page_id)) return;

    $schema = [
        '@context' => 'https://schema.org',
        '@type' => 'BreadcrumbList',
        'itemListElement' => [
            [
                '@type' => 'ListItem',
                'position' => 1,
                'name' => 'Home',
                'item' => home_url('/'),
            ],
            [
                '@type' => 'ListItem',
                'position' => 2,
                'name' => get_the_title($page_id),
                'item' => get_permalink($page_id),
            ],
        ],
    ];

    echo '<script type="application/ld+json">' . wp_json_encode($schema, JSON_UNESCAPED_SLASHES) . '</script>' . "\n";
}, 5);

// =============================================================
// 4. Helper: Check if page is a child of /lp/
// =============================================================
function _si_is_lp_page($page_id) {
    $lp_page = get_page_by_path('lp');
    if (!$lp_page) return false;

    $check_id = wp_get_post_parent_id($page_id);
    while ($check_id) {
        if ($check_id == $lp_page->ID) return true;
        $check_id = wp_get_post_parent_id($check_id);
    }
    return false;
}

// =============================================================
// 5. Security headers
// =============================================================
add_action('send_headers', function () {
    if (headers_sent()) return;

    header('Strict-Transport-Security: max-age=31536000; includeSubDomains');
    header('X-Content-Type-Options: nosniff');
    header('X-Frame-Options: SAMEORIGIN');
    header('Referrer-Policy: strict-origin-when-cross-origin');
});

// =============================================================
// 6. Remove x-powered-by header
// =============================================================
add_action('send_headers', function () {
    if (function_exists('header_remove')) {
        header_remove('X-Powered-By');
    }
});
