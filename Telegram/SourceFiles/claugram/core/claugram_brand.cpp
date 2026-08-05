/*
This file is part of ClauGram, an unofficial Telegram client based on
Telegram Desktop. ClauGram is distributed under GPLv3 with the OpenSSL
exception, extended to this file.

For license and copyright information please see the LICENSE and LEGAL
files in the repository root.
*/
#include "claugram/core/claugram_brand.h"

#include "claugram/core/claugram_options.h"
#include "base/options.h"
#include "ui/style/style_palette_colorizer.h"
#include "window/themes/window_themes_embedded.h"

namespace ClauGram {

QColor BrandAccent() {
	return QColor(0x12, 0xC7, 0x8F);
}

style::colorizer BrandColorizer(
		const Window::Theme::EmbeddedScheme &scheme) {
	if (!base::options::value<bool>(kOptionBrandColors)) {
		return {};
	}
	return Window::Theme::ColorizerFrom(scheme, BrandAccent());
}

} // namespace ClauGram
