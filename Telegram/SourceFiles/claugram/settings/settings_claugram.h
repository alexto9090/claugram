/*
This file is part of ClauGram, an unofficial Telegram client based on
Telegram Desktop. ClauGram is distributed under GPLv3 with the OpenSSL
exception, extended to this file.

For license and copyright information please see the LICENSE and LEGAL
files in the repository root.
*/
#pragma once

#include "settings/settings_common_session.h"

namespace ClauGram {

class SettingsSection final : public ::Settings::Section<SettingsSection> {
public:
	SettingsSection(
		QWidget *parent,
		not_null<Window::SessionController*> controller);

	[[nodiscard]] rpl::producer<QString> title() override;

private:
	void setupContent();

};

[[nodiscard]] ::Settings::Type SettingsId();

} // namespace ClauGram
