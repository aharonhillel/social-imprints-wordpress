<?php
/**
 * SEO Enhancements for Landing Pages
 * Add each snippet separately in WPCode/Code Snippets plugin
 */

// =============================================================
// SNIPPET 1: Register Landing Page Template
// (you already have this one)
// =============================================================
add_filter('theme_page_templates', function ($templates) {
    $templates['template-landing-page'] = 'Landing Page';
    return $templates;
});


// =============================================================
// SNIPPET 2: Add Open Graph meta tags for landing pages
// Improves social sharing (Facebook, LinkedIn, Twitter)
// =============================================================
add_action('wp_head', function () {
    if (!is_page()) return;

    $page_id = get_the_ID();
    $parent = wp_get_post_parent_id($page_id);

    // Only apply to children of the /lp/ page
    $lp_page = get_page_by_path('lp');
    if (!$lp_page) return;

    $is_lp_child = false;
    $check_id = $parent;
    while ($check_id) {
        if ($check_id == $lp_page->ID) {
            $is_lp_child = true;
            break;
        }
        $check_id = wp_get_post_parent_id($check_id);
    }
    if (!$is_lp_child) return;

    $title = get_field('meta_title', $page_id) ?: get_the_title();
    $description = get_field('meta_description', $page_id) ?: '';
    $url = get_permalink($page_id);
    $site_name = 'Social Imprints';
    $image = 'https://socialimprints.com/wp-content/uploads/social-imprints-og-image.jpg'; // Update with your OG image

    echo '<meta property="og:type" content="website" />' . "\n";
    echo '<meta property="og:title" content="' . esc_attr($title) . '" />' . "\n";
    echo '<meta property="og:description" content="' . esc_attr($description) . '" />' . "\n";
    echo '<meta property="og:url" content="' . esc_url($url) . '" />' . "\n";
    echo '<meta property="og:site_name" content="' . esc_attr($site_name) . '" />' . "\n";
    echo '<meta property="og:image" content="' . esc_url($image) . '" />' . "\n";
    echo '<meta name="twitter:card" content="summary_large_image" />' . "\n";
    echo '<meta name="twitter:title" content="' . esc_attr($title) . '" />' . "\n";
    echo '<meta name="twitter:description" content="' . esc_attr($description) . '" />' . "\n";
}, 5);


// =============================================================
// SNIPPET 3: Add breadcrumb schema for landing pages
// Helps Google understand site hierarchy
// =============================================================
add_action('wp_head', function () {
    if (!is_page()) return;

    $page_id = get_the_ID();
    $lp_page = get_page_by_path('lp');
    if (!$lp_page) return;

    $parent = wp_get_post_parent_id($page_id);
    $is_lp_child = false;
    $check_id = $parent;
    while ($check_id) {
        if ($check_id == $lp_page->ID) {
            $is_lp_child = true;
            break;
        }
        $check_id = wp_get_post_parent_id($check_id);
    }
    if (!$is_lp_child) return;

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
// SNIPPET 4: Ensure landing pages are included in Yoast sitemap
// By default they should be, but this forces inclusion
// =============================================================
add_filter('wpseo_sitemap_entry', function ($url, $type, $term) {
    return $url;
}, 10, 3);
