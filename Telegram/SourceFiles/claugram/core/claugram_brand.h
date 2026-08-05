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

[[nodiscard]] bool BrandColorsEnabled();
[[nodiscard]] QColor BrandAccent();

[[nodiscard]] QString NightThemePath();
[[nodiscard]] QString DayThemePath();

[[nodiscard]] style::colorizer BrandColorizer(
	const Window::Theme::EmbeddedScheme &scheme);

// Repoints the built-in Day and Tinted cards at the ClauGram themes. Keeping
// this here rather than inline in EmbeddedThemes() keeps the upstream hook to
// a single line and the branding rules in one place.
void ApplyBrandSchemes(std::vector<Window::Theme::EmbeddedScheme> &schemes);

// Loads the ClauGram day theme when the app starts in light mode with no theme
// of its own saved. Upstream has no equivalent: "light" means "reset to the
// compiled palette", so without this a fresh profile on a light OS would never
// load a theme file at all.
void EnsureBrandDayTheme();

} // namespace ClauGram
