/*
This file is part of ClauGram, an unofficial Telegram client based on
Telegram Desktop. ClauGram is distributed under GPLv3 with the OpenSSL
exception, extended to this file.

For license and copyright information please see the LICENSE and LEGAL
files in the repository root.
*/
#include "claugram/settings/settings_claugram.h"

#include "claugram/core/claugram_options.h"
#include "claugram/core/claugram_version.h"
#include "settings/settings_common.h"
#include "base/options.h"
#include "base/timer.h"
#include "core/application.h"
#include "lang/lang_keys.h"
#include "ui/boxes/confirm_box.h"
#include "ui/vertical_list.h"
#include "ui/widgets/buttons.h"
#include "ui/wrap/vertical_layout.h"
#include "window/window_controller.h"
#include "window/window_session_controller.h"
#include "styles/style_settings.h"

namespace ClauGram {
namespace {

using ::Settings::Button;

void AddOptionToggle(
		not_null<Window::Controller*> window,
		not_null<Ui::VerticalLayout*> container,
		const char id[]) {
	auto &option = base::options::lookup<bool>(id);
	const auto name = option.name().isEmpty() ? option.id() : option.name();

	const auto button = container->add(object_ptr<Button>(
		container,
		rpl::single(name),
		st::settingsButtonNoIcon
	))->toggleOn(rpl::single(option.value()));

	const auto restarter = option.restartRequired()
		? button->lifetime().make_state<base::Timer>()
		: nullptr;
	if (restarter) {
		restarter->setCallback([=] {
			window->show(Ui::MakeConfirmBox({
				.text = tr::lng_settings_need_restart(),
				.confirmed = [] { Core::Restart(); },
				.confirmText = tr::lng_settings_restart_now(),
				.cancelText = tr::lng_settings_restart_later(),
			}));
		});
	}

	button->toggledChanges(
	) | rpl::on_next([=, &option](bool toggled) {
		option.set(toggled);
		if (restarter) {
			restarter->callOnce(st::settingsButtonNoIcon.toggle.duration);
		}
	}, button->lifetime());

	const auto &description = option.description();
	if (!description.isEmpty()) {
		Ui::AddSkip(container, st::settingsCheckboxesSkip);
		Ui::AddDividerText(container, rpl::single(description));
		Ui::AddSkip(container, st::settingsCheckboxesSkip);
	}
}

void SetupClauGram(
		not_null<Window::Controller*> window,
		not_null<Ui::VerticalLayout*> container) {
	Ui::AddSkip(container);
	Ui::AddSubsectionTitle(container, rpl::single(u"Appearance"_q));

	AddOptionToggle(window, container, kOptionBrandColors);

	Ui::AddSkip(container);
	Ui::AddSubsectionTitle(container, rpl::single(u"Chats"_q));

	AddOptionToggle(window, container, kOptionCompactChatList);
	AddOptionToggle(window, container, kOptionMessageSeconds);

	Ui::AddSkip(container);
	Ui::AddSubsectionTitle(container, rpl::single(u"About"_q));
	Ui::AddDividerText(container, rpl::single(u"ClauGram %1, based on Telegram Desktop %2.\n\nAn unofficial app using the Telegram API. Not affiliated with or endorsed by Telegram."_q
		.arg(kVersionStr)
		.arg(kUpstreamBaseStr)));
}

} // namespace

SettingsSection::SettingsSection(
	QWidget *parent,
	not_null<Window::SessionController*> controller)
: Section(parent, controller) {
	setupContent();
}

rpl::producer<QString> SettingsSection::title() {
	return rpl::single(u"ClauGram"_q);
}

void SettingsSection::setupContent() {
	const auto content = Ui::CreateChild<Ui::VerticalLayout>(this);

	SetupClauGram(&controller()->window(), content);

	Ui::ResizeFitChild(this, content);
}

::Settings::Type SettingsId() {
	return SettingsSection::Id();
}

} // namespace ClauGram
