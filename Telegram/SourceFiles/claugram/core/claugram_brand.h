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

// Reconciles the applied theme with the brand-colours option at startup.
// InitialLoadTheme restores whatever theme tdata cached, which wins over our
// default path, so a profile that ever ran stock Telegram keeps its embedded
// theme. This replaces an upstream embedded theme (or the empty compiled
// default) with the matching ClauGram one when the option is on, and undoes it
// when off - never touching a theme the user loaded from a file.
// It also keeps our full-size gradient wallpapers from being tiled: upstream
// persists a night "tile" flag meant for its 1x1 night wallpaper. That check
// runs now and again after every later theme application.
void EnsureBrandThemes();

} // namespace ClauGram
