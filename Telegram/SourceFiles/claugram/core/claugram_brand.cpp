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
#include "window/themes/window_theme.h"
#include "window/themes/window_themes_embedded.h"

namespace ClauGram {
namespace {

constexpr auto kNightTheme = ":/gui/claugram-night.tdesktop-theme";
constexpr auto kDayTheme = ":/gui/claugram-day.tdesktop-theme";
constexpr auto kUpstreamNightTheme = ":/gui/night.tdesktop-theme";
constexpr auto kUpstreamDayTheme = ":/gui/day-blue.tdesktop-theme";

} // namespace

bool BrandColorsEnabled() {
	return base::options::value<bool>(kOptionBrandColors);
}

QColor BrandAccent() {
	return QColor(0x12, 0xC7, 0x8F);
}

QString NightThemePath() {
	return QString::fromUtf8(
		BrandColorsEnabled() ? kNightTheme : kUpstreamNightTheme);
}

QString DayThemePath() {
	// Empty with branding off: upstream represents "default light" as the
	// empty path, meaning the compiled palette.
	return BrandColorsEnabled() ? QString::fromUtf8(kDayTheme) : QString();
}

style::colorizer BrandColorizer(
		const Window::Theme::EmbeddedScheme &scheme) {
	if (!BrandColorsEnabled()) {
		return {};
	}
	return Window::Theme::ColorizerFrom(scheme, BrandAccent());
}

void ApplyBrandSchemes(
		std::vector<Window::Theme::EmbeddedScheme> &schemes) {
	if (!BrandColorsEnabled()) {
		return;
	}
	const auto accent = BrandAccent();
	for (auto &scheme : schemes) {
		switch (scheme.type) {
		case Window::Theme::EmbeddedType::DayBlue:
			scheme.path = QString::fromUtf8(kDayTheme);
			scheme.background = QColor(0xEF, 0xEE, 0xF5);
			scheme.sent = QColor(0xDF, 0xF7, 0xEC);
			scheme.received = QColor(0xFF, 0xFF, 0xFF);
			scheme.radiobuttonInactive = QColor(0xFF, 0xFF, 0xFF);
			scheme.radiobuttonActive = accent;
			scheme.accentColor = accent;
			break;
		case Window::Theme::EmbeddedType::Night:
			scheme.path = QString::fromUtf8(kNightTheme);
			scheme.background = QColor(0x1A, 0x1A, 0x22);
			scheme.sent = QColor(0x16, 0x35, 0x2B);
			scheme.received = QColor(0x23, 0x22, 0x30);
			scheme.radiobuttonInactive = QColor(0x70, 0x6F, 0x7B);
			scheme.radiobuttonActive = accent;
			scheme.accentColor = accent;
			break;
		default:
			break;
		}
	}
}

void EnsureBrandThemes() {
	// InitialLoadTheme restores whatever theme is cached in tdata, and that
	// wins over the default path our hooks provide. A profile that ever ran
	// stock Telegram (or an older build) therefore keeps its embedded theme
	// and never sees the ClauGram one. Reconcile the applied theme with the
	// brand option here, once, at startup.
	const auto current =
		Window::Theme::Background()->themeObject().pathAbsolute;
	const auto night = Window::Theme::IsNightMode();
	const auto isOurs = current.startsWith(u":/gui/claugram-"_q);

	if (BrandColorsEnabled()) {
		const auto ours = night
			? Window::Theme::NightThemePath()
			: Window::Theme::DayThemePath();
		if (current == ours) {
			return;
		}
		// Only replace an upstream embedded theme (or the empty compiled
		// default). A theme the user loaded from a file is left untouched.
		const auto replaceable = current.isEmpty()
			|| (current.startsWith(u":/gui/"_q) && !isOurs);
		if (!replaceable) {
			return;
		}
		Window::Theme::ApplyDefaultWithPath(ours);
	} else {
		// Brand colours off: undo any ClauGram theme applied earlier so the
		// option genuinely restores the stock Telegram look.
		if (!isOurs) {
			return;
		}
		Window::Theme::ApplyDefaultWithPath(night
			? Window::Theme::NightThemePath()
			: QString());
	}
	Window::Theme::KeepApplied();
}

} // namespace ClauGram
