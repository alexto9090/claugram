/*
This file is part of ClauGram, an unofficial Telegram client based on
Telegram Desktop. ClauGram is distributed under GPLv3 with the OpenSSL
exception, extended to this file.

For license and copyright information please see the LICENSE and LEGAL
files in the repository root.
*/
#include "claugram/core/claugram_options.h"

#include "base/options.h"

namespace ClauGram {
namespace {

base::options::toggle BrandColors({
	.id = kOptionBrandColors,
	.name = "ClauGram brand colors",
	.description = "Use the emerald ClauGram identity for the built-in"
		" themes. Turn off for stock Telegram colors.",
	.defaultValue = true,
	.restartRequired = true,
});

base::options::toggle CompactChatList({
	.id = kOptionCompactChatList,
	.name = "Compact chat list",
	.description = "Show single-line chat rows without the message preview.",
	.restartRequired = true,
});

base::options::toggle MessageSeconds({
	.id = kOptionMessageSeconds,
	.name = "Message timestamps with seconds",
	.description = "Show seconds in the time next to each message."
		" Already displayed messages keep their current format until restart.",
	.restartRequired = true,
});

} // namespace

const char kOptionBrandColors[] = "claugram-brand-colors";
const char kOptionCompactChatList[] = "claugram-compact-chat-list";
const char kOptionMessageSeconds[] = "claugram-message-seconds";

} // namespace ClauGram
