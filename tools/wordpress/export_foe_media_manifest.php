<?php

$uploads = wp_upload_dir();

$ids = get_posts([
    'post_type'      => 'attachment',
    'post_status'    => 'inherit',
    'post_mime_type' => 'image',
    'posts_per_page' => -1,
    'fields'         => 'ids',
]);

$media = [];

foreach ($ids as $id) {
    $path = get_post_meta($id, '_wp_attached_file', true);

    if (strpos($path, 'FOE/') !== 0) {
        continue;
    }

    $meta = wp_get_attachment_metadata($id);
    if (!is_array($meta)) {
        continue;
    }

    $sizes = [];

    foreach (($meta['sizes'] ?? []) as $name => $size) {
        $url = wp_get_attachment_image_url($id, $name);
        if (!$url) {
            continue;
        }

        $sizes[$name] = [
            'width'  => (int) ($size['width'] ?? 0),
            'height' => (int) ($size['height'] ?? 0),
            'url'    => $url,
        ];
    }

    $media[$path] = [
        'attachment_id' => (int) $id,
        'canonical_path' => $path,
        'canonical_url'  => wp_get_attachment_url($id),
        'mime_type'      => get_post_mime_type($id),
        'title'          => get_the_title($id),
        'alt_text'       => get_post_meta($id, '_wp_attachment_image_alt', true),
        'caption'        => wp_get_attachment_caption($id) ?: null,
        'width'          => (int) ($meta['width'] ?? 0),
        'height'         => (int) ($meta['height'] ?? 0),
        'sizes'          => $sizes,
    ];
}

ksort($media);

echo wp_json_encode([
    'schema_version' => 1,
    'site' => [
        'url'         => get_option('siteurl'),
        'uploads_url' => $uploads['baseurl'],
    ],
    'media' => $media,
], JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE);

echo PHP_EOL;
