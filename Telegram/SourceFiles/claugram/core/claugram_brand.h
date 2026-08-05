/*
This file is part of ClauGram, an unofficial Telegram client based on
Telegram Desktop. ClauGram is distributed under GPLv3 with the OpenSSL
exception, extended to this file.

For license and copyright information please see the LICENSE and LEGAL
files in the repository root.
*/
#pragma once

namespace style {
struct colorizer;
} // namespace style

namespace Window::Theme {
struct EmbeddedScheme;
} // namespace Window::Theme

namespace ClauGram {

[[nodiscard]] QColor BrandAccent();

[[nodiscard]] style::colorizer BrandColorizer(
	const Window::Theme::EmbeddedScheme &scheme);

} // namespace ClauGram
