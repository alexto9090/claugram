/*
This file is part of ClauGram, an unofficial Telegram client based on
Telegram Desktop. ClauGram is distributed under GPLv3 with the OpenSSL
exception, extended to this file.

For license and copyright information please see the LICENSE and LEGAL
files in the repository root.
*/
#include "claugram/features/timestamps.h"

#include "claugram/core/claugram_options.h"
#include "base/options.h"

#include <QtCore/QLocale>

namespace ClauGram {
namespace {

// The locale's short time pattern is the one users already see, so seconds are
// spliced into it rather than switching to LongFormat, which would also drag in
// the timezone name. Patterns without a two-digit minute field are left alone:
// inventing a position for seconds there would be worse than showing none.
[[nodiscard]] QString TimeFormatWithSeconds(const QLocale &locale) {
	auto format = locale.timeFormat(QLocale::ShortFormat);
	if (format.contains(u"ss"_q)) {
		return format;
	}
	const auto minutes = format.indexOf(u"mm"_q);
	if (minutes < 0) {
		return format;
	}
	format.insert(minutes + 2, u":ss"_q);
	return format;
}

} // namespace

QString FormatMessageTime(QTime time) {
	const auto locale = QLocale();
	return base::options::value<bool>(kOptionMessageSeconds)
		? locale.toString(time, TimeFormatWithSeconds(locale))
		: locale.toString(time, QLocale::ShortFormat);
}

} // namespace ClauGram
