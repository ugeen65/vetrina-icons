#!/usr/bin/env python3
"""Turns the rendered masters into an installable freedesktop icon theme."""
import os, shutil, sys
import numpy as np
from PIL import Image, ImageFilter
RAW = '../raw/'
OUT = '../Vetrina'
SIZES = [16, 22, 24, 32, 48, 64, 96, 128, 256, 512]

# master -> (context, "alias alias ...")
P, D, A, M, C, S, E = 'places', 'devices', 'apps', 'mimetypes', 'categories', 'status', 'emblems'
MAP = [
 # ---- folders
 ('folder', P, 'folder inode-directory gtk-directory folder-blue folder-default'),
 ('folder', M, 'inode-directory'),
 ('folder-open', P, 'folder-open folder-drag-accept folder-visiting'),
 ('folder-open', S, 'folder-open folder-drag-accept folder-visiting'),
 ('folder-documents', P, 'folder-documents folder-document folder-text'),
 ('folder-download', P, 'folder-download folder-downloads'),
 ('folder-music', P, 'folder-music folder-sound folder-audio'),
 ('folder-pictures', P, 'folder-pictures folder-picture folder-images folder-image folder-photo'),
 ('folder-videos', P, 'folder-videos folder-video folder-movies'),
 ('user-home', P, 'user-home folder-home gnome-fs-home'),
 ('user-desktop', P, 'user-desktop folder-desktop desktop gnome-fs-desktop'),
 ('folder-templates', P, 'folder-templates'),
 ('folder-publicshare', P, 'folder-publicshare folder-public folder-shared'),
 ('folder-remote', P, 'folder-remote folder-network folder-html folder-ftp folder-smb'),
 ('folder-recent', P, 'folder-recent document-open-recent folder-temp'),
 ('folder-favorites', P, 'folder-favorites folder-favorite folder-bookmark folder-bookmarks'),
 ('folder-git', P, 'folder-git folder-github folder-gitlab folder-projects folder-project folder-development folder-code'),
 ('folder-games', P, 'folder-games folder-game'),
 ('folder-cloud', P, 'folder-cloud folder-onedrive folder-owncloud folder-nextcloud'),
 ('folder-saved-search', P, 'folder-saved-search folder-system'),
 ('folder-locked', P, 'folder-locked folder-private'),
 ('user-trash', P, 'user-trash trash-empty gnome-stock-trash'),
 ('user-trash', S, 'user-trash'),
 ('user-trash-full', P, 'user-trash-full trash-full gnome-stock-trash-full'),
 ('user-trash-full', S, 'user-trash-full'),
 ('emblem-favorite', P, 'user-bookmarks starred'),
 ('network-server', P, 'network-server server'),
 ('applications-internet', P, 'network-workgroup'),
 # ---- devices
 ('computer', D, 'computer video-display display monitor'),
 ('computer', A, 'preferences-desktop-display video-display cs-display'),
 ('computer', P, 'computer'),
 ('computer-laptop', D, 'computer-laptop laptop'),
 ('phone', D, 'phone smartphone phone-apple-iphone pda'),
 ('phone', A, 'phone org.gnome.Shell.Extensions.GSConnect kdeconnect org.kde.kdeconnect iphone'),
 ('input-tablet', D, 'input-tablet tablet'),
 ('input-tablet', A, 'input-tablet preferences-desktop-tablet cs-tablet'),
 ('printer', D, 'printer printer-network printer-remote'),
 ('printer', A, 'printer system-config-printer printers cs-printer cs-printers preferences-desktop-printer gnome-dev-printer'),
 ('scanner', D, 'scanner'),
 ('scanner', A, 'scanner simple-scan org.gnome.SimpleScan document-scanner skanlite xsane org.kde.skanlite'),
 ('camera-photo', D, 'camera-photo camera'),
 ('camera-photo', A, 'camera-photo gphoto2'),
 ('camera-web', D, 'camera-web webcam'),
 ('camera-web', A, 'camera-web cheese org.gnome.Cheese org.gnome.Snapshot webcamoid guvcview kamoso'),
 ('camera-video', D, 'camera-video'),
 ('camera-video', A, 'camera-video simplescreenrecorder peek com.uploadedlobster.peek kazam io.github.seadve.Kooha vokoscreen'),
 ('input-keyboard', D, 'input-keyboard keyboard'),
 ('input-keyboard', A, 'input-keyboard preferences-desktop-keyboard preferences-desktop-keyboard-shortcuts cs-keyboard cs-input-method input-method im-chooser mintlocale-im onboard'),
 ('input-mouse', D, 'input-mouse input-touchpad'),
 ('input-mouse', A, 'input-mouse preferences-desktop-mouse cs-mouse preferences-desktop-peripherals preferences-desktop-touchpad'),
 ('input-gaming', D, 'input-gaming'),
 ('input-gaming', A, 'input-gaming gamepad jstest-gtk antimicrox'),
 ('audio-headphones', D, 'audio-headphones audio-headset headphones'),
 ('audio-headphones', A, 'audio-headphones podcasts org.gnome.Podcasts gpodder de.haeckerfelix.Podcasts'),
 ('audio-speakers', D, 'audio-speakers audio-card audio-subwoofer'),
 ('audio-speakers', A, 'audio-card preferences-desktop-sound sound cs-sound'),
 ('audio-input-microphone', D, 'audio-input-microphone audio-input-line'),
 ('audio-input-microphone', A, 'audacity org.audacityteam.Audacity tenacity org.gnome.Decibels ardour'),
 ('battery', D, 'battery'),
 ('battery', A, 'battery gnome-power-manager org.gnome.PowerStats xfce4-power-manager xfce4-battery-plugin'),
 ('drive-removable-media', D, 'drive-removable-media drive-removable-media-usb media-removable drive-harddisk-usb-stick media-flash-usb'),
 ('drive-removable-media', A, 'mintstick usb-creator usb-creator-gtk org.fedoraproject.MediaWriter mediawriter io.gitlab.adhami3310.Impression ventoy balena-etcher startup-disk-creator'),
 ('drive-harddisk-external', D, 'drive-harddisk-external drive-harddisk-usb drive-harddisk-ieee1394'),
 ('drive-harddisk', D, 'drive-harddisk drive-harddisk-system harddrive gnome-dev-harddisk drive-multidisk'),
 ('drive-harddisk-solidstate', D, 'drive-harddisk-solidstate'),
 ('media-flash', D, 'media-flash media-memory media-memory-sd media-flash-sd-mmc drive-removable-media-flash'),
 ('media-floppy', D, 'media-floppy media-zip'),
 ('media-optical', D, 'media-optical media-optical-cd media-optical-dvd media-optical-bd media-optical-cd-audio media-optical-audio media-optical-data media-optical-video media-optical-recordable'),
 ('drive-optical', D, 'drive-optical drive-cdrom'),
 ('multimedia-player', D, 'multimedia-player'),
 ('network-wireless', D, 'network-wireless modem network-card'),
 ('network-wireless', A, 'network-wireless preferences-system-network cs-network nm-device-wireless preferences-system-network-wireless router'),
 ('network-wired', D, 'network-wired'),
 ('network-wired', A, 'nm-connection-editor network-wired preferences-system-network-ethernet'),
 ('network-server', D, 'network-server'),
 ('network-server', A, 'network-server cockpit org.cockpit_project.CockpitClient remmina org.remmina.Remmina gnome-connections org.gnome.Connections filezilla org.filezillaproject.Filezilla putty'),
 # ---- apps: everyday
 ('web-browser', A, 'web-browser internet-web-browser epiphany org.gnome.Epiphany gnome-web-browser webapp-manager konqueror midori falkon x-www-browser'),
 ('applications-internet', A, 'gnome-nettool preferences-system-sharing cs-online-accounts goa-panel preferences-online-accounts network-workgroup cs-connection'),
 ('internet-mail', A, 'internet-mail mail-client email emblem-mail evolution org.gnome.Evolution geary org.gnome.Geary mail-app claws-mail sylpheed kmail xapp-mail'),
 ('internet-chat', A, 'internet-chat empathy pidgin polari org.gnome.Polari hexchat io.github.Hexchat weechat dino im.dino.Dino fractal org.gnome.Fractal irc-chat xchat chat preferences-desktop-chat im-client'),
 ('accessories-text-editor', A, 'accessories-text-editor text-editor gedit org.gnome.gedit org.gnome.TextEditor xed org.x.editor pluma mousepad leafpad kate org.kde.kate kwrite featherpad micro nano'),
 ('accessories-notes', A, 'accessories-notes sticky stickynotes bijiben org.gnome.Notes gnote tomboy knotes xfce4-notes-plugin com.github.fabiocolacio.marker'),
 ('utilities-terminal', A, 'utilities-terminal terminal gnome-terminal org.gnome.Terminal org.gnome.Console org.gnome.Ptyxis org.gnome.Ptyxis.Devel ptyxis xterm konsole org.kde.konsole xfce4-terminal mate-terminal tilix com.gexperts.Tilix terminator guake yakuake openterm lxterminal kitty Alacritty foot x-terminal-emulator mc'),
 ('accessories-calculator', A, 'accessories-calculator calc gnome-calculator org.gnome.Calculator galculator kcalc mate-calc qalculate io.github.Qalculate'),
 ('x-office-calendar', A, 'x-office-calendar office-calendar calendar gnome-calendar org.gnome.Calendar cs-date-time korganizer evolution-calendar'),
 ('x-office-calendar', M, 'x-office-calendar text-calendar text-x-vcalendar'),
 ('x-office-address-book', A, 'x-office-address-book contacts gnome-contacts org.gnome.Contacts kaddressbook'),
 ('x-office-address-book', M, 'x-office-address-book text-x-vcard text-vcard'),
 ('multimedia-photo-manager', A, 'multimedia-photo-manager multimedia-photo-viewer image-viewer eog org.gnome.eog org.gnome.Loupe xviewer eom pix gthumb org.gnome.gThumb shotwell org.gnome.Shotwell org.gnome.Photos gnome-photos gwenview digikam ristretto photos nomacs'),
 ('multimedia-audio-player', A, 'multimedia-audio-player rhythmbox org.gnome.Rhythmbox3 gnome-music org.gnome.Music lollypop org.gnome.Lollypop elisa clementine strawberry audacious io.bassi.Amberol amberol quodlibet deadbeef music-player banshee amarok juk com.github.neithern.g4music'),
 ('multimedia-video-player', A, 'multimedia-video-player totem org.gnome.Totem org.gnome.Showtime celluloid io.github.celluloid_player.Celluloid xplayer parole mpv smplayer com.github.rafostar.Clapper dragonplayer haruna org.kde.haruna video-player'),
 ('video-editor', A, 'video-editor pitivi org.pitivi.Pitivi avidemux org.avidemux.Avidemux video-trimmer org.gnome.gitlab.YaLTeR.VideoTrimmer identity losslesscut'),
 ('radio', A, 'radio shortwave de.haeckerfelix.Shortwave gradio gnomeradio hypnotix radiotray radiotray-ng goodvibes'),
 ('gnome-sound-recorder', A, 'gnome-sound-recorder org.gnome.SoundRecorder sound-recorder'),
 ('multimedia-volume-control', A, 'multimedia-volume-control pavucontrol org.pulseaudio.pavucontrol gnome-volume-control alsamixergui easyeffects com.github.wwmm.easyeffects pulseeffects qjackctl helvum'),
 ('brasero', A, 'brasero disk-burner k3b xfburn org.gnome.Brasero sound-juicer asunder soundconverter'),
 ('weather-few-clouds', A, 'org.gnome.Weather gnome-weather weather-app weather mateweather'),
 ('weather-few-clouds', S, 'weather-few-clouds'),
 ('maps', A, 'maps gnome-maps org.gnome.Maps marble preferences-desktop-locale-region find-location viking'),
 ('preferences-system-time', A, 'preferences-system-time clock clocks org.gnome.clocks gnome-clocks alarm-clock kalarm time-admin cs-date-time-clock preferences-system-date-time'),
 ('x-office-tasks', A, 'x-office-tasks org.gnome.Todo gnome-todo io.github.alainm23.planify com.github.alainm23.planner gtg getting-things-gnome endeavour evolution-tasks org.gnome.Todo.Devel'),
 ('applets-screenshooter', A, 'applets-screenshooter org.gnome.Screenshot gnome-screenshot screenshot screenshooter xfce4-screenshooter spectacle org.kde.spectacle flameshot org.flameshot.Flameshot shutter ksnip'),
 ('accessories-dictionary', A, 'accessories-dictionary org.gnome.Dictionary gnome-dictionary goldendict calibre-gui com.calibre_ebook.calibre library mate-dictionary artha'),
 ('x-office-ebook-reader', A, 'x-office-ebook-reader ebook-reader com.github.johnfactotum.Foliate foliate thingy bookworm org.gnome.Books gnome-books fbreader calibre-viewer calibre-ebook-edit novelwriter io.novelwriter.novelWriter'),
 ('accessories-document-viewer', A, 'accessories-document-viewer document-viewer evince org.gnome.Evince org.gnome.Papers xreader atril okular org.kde.okular zathura qpdfview pdfarranger com.github.jeromerobert.pdfarranger com.github.junrrein.PDFSlicer'),
 # ---- office and graphics
 ('x-office-document', A, 'x-office-document abiword org.gnome.AbiWord ooo-writer openoffice-writer wps-office-wps'),
 ('x-office-spreadsheet', A, 'x-office-spreadsheet gnumeric org.gnumeric.gnumeric ooo-calc openoffice-calc'),
 ('x-office-presentation', A, 'x-office-presentation ooo-impress openoffice-impress'),
 ('office-database', A, 'office-database ooo-base sqlitebrowser org.sqlitebrowser.sqlitebrowser dbeaver io.dbeaver.DBeaverCommunity libreoffice-database'),
 ('applications-graphics', A, 'drawing com.github.maoschanz.drawing pinta com.github.PintaProject.Pinta mypaint kolourpaint org.kde.kolourpaint tuxpaint image-editor'),
 ('applications-engineering', A, 'x-office-drawing ooo-draw openoffice-draw librecad freecad org.freecadweb.FreeCAD com.sweethome3d.Sweethome3d sweethome3d qcad'),
 ('applications-finance', A, 'gnucash org.gnucash.GnuCash homebank fr.free.Homebank kmymoney skrooge denaro org.nickvision.money'),
 ('wallet', A, 'wallet kwalletmanager gnome-wallet conto'),
 # ---- system
 ('preferences-system', A, 'preferences-system org.gnome.Settings gnome-control-center gnome-settings cinnamon-settings cinnamon-control-center systemsettings xfce4-settings preferences-desktop cs-general settings org.gnome.Settings.Devel preferences-other mate-control-center'),
 ('applications-utilities', A, 'org.gnome.tweaks gnome-tweaks org.gnome.TweakTool gnome-tweak-tool ca.desrt.dconf-editor dconf-editor utilities-tweak-tool mate-tweak com.github.tchx84.Flatseal flatseal preferences-system-tools xapp-configure'),
 ('system-software-install', A, 'system-software-install org.gnome.Software gnome-software mintinstall software-store io.github.kolunmi.Bazaar bazaar plasmadiscover muondiscover ubuntu-software pamac pamac-manager software-center appcenter'),
 ('package-x-generic', A, 'synaptic gdebi gdebi-gtk package-manager system-installer package org.gnome.PackageUpdater captain mintsources software-sources software-properties software-properties-gtk io.github.flattool.Warehouse io.github.dvlv.boxbuddyrs com.ranfdev.DistroShelf'),
 ('package-x-generic', A, 'file-roller org.gnome.FileRoller archive-manager ark org.kde.ark engrampa xarchiver peazip'),
 ('system-software-update', A, 'system-software-update update-manager mintupdate mintupdate-up-to-date software-update-available gpk-update-viewer update-notifier preferences-system-update topgrade grsync luckybackup'),
 ('utilities-system-monitor', A, 'utilities-system-monitor system-monitor org.gnome.SystemMonitor gnome-system-monitor net.nokyan.Resources io.missioncenter.MissionCenter mate-system-monitor xfce4-taskmanager org.kde.ksysguard ksysguard org.kde.plasma-systemmonitor htop btop stacer psensor'),
 ('gnome-disks', A, 'gnome-disks org.gnome.DiskUtility disk-utility gparted partitionmanager org.kde.partitionmanager palimpsest blivet-gui'),
 ('drive-harddisk', A, 'baobab org.gnome.baobab filelight disk-usage-analyzer org.gnome.Baobab'),
 ('deja-dup', A, 'deja-dup org.gnome.DejaDup org.gnome.World.PikaBackup backintime backintime-qt net.launchpad.backintime mintbackup backup preferences-system-backup backups'),
 ('timeshift', A, 'timeshift timeshift-gtk snapper btrfs-assistant'),
 ('dialog-password', A, 'dialog-password seahorse org.gnome.seahorse.Application org.gnome.World.Secrets preferences-desktop-user-password password-manager kgpg gcr-key keyring-manager preferences-system-login cs-login lightdm-settings'),
 ('dialog-password', S, 'dialog-password'),
 ('system-lock-screen', A, 'system-lock-screen gnome-lockscreen cs-privacy preferences-system-privacy preferences-desktop-screensaver-lock lock'),
 ('system-lock-screen', S, ' locked security-medium'),
 ('security-high', A, 'security-high gufw firewall-config preferences-security-firewall preferences-system-firewall org.fedoraproject.FirewallConfig firewall-applet opensnitch opensnitch-ui cs-firewall'),
 ('security-high', S, 'security-high firewall'),
 ('system-users', A, 'system-users cs-user cs-users-groups user-info preferences-system-users users config-users kuser cs-user-accounts'),
 ('system-search', A, 'system-search catfish org.xfce.Catfish gnome-search-tool search preferences-system-search kfind recoll angrysearch fsearch io.github.cboxdoerfer.FSearch bulky'),
 ('utilities-log-viewer', A, 'utilities-log-viewer org.gnome.Logs gnome-logs logview gnome-system-log ksystemlog mintreport system-reports'),
 ('system-run', A, 'system-run launch gnome-run cs-startup-programs preferences-desktop-startup preferences-system-session session-properties'),
 ('application-x-addon', A, 'org.gnome.Extensions org.gnome.Shell.Extensions extensions preferences-plugin cs-extensions cs-applets cs-desklets com.mattjakeman.ExtensionManager application-x-addon preferences-desktop-applets gnome-shell-extension-prefs'),
 ('application-x-addon', M, 'application-x-addon'),
 ('preferences-desktop-theme', A, 'preferences-desktop-theme cs-themes cs-theme preferences-desktop-color preferences-color colorhug gcolor3 nl.hjdskes.gcolor3 com.github.finefindus.eyedropper gpick kcolorchooser color-picker preferences-desktop-gtktheme com.github.GradienceTeam.Gradience'),
 ('preferences-desktop-wallpaper', A, 'preferences-desktop-wallpaper cs-backgrounds background preferences-desktop-background org.gabmus.hydrapaper com.github.calo001.fondo variety nitrogen'),
 ('preferences-desktop-font', A, 'preferences-desktop-font cs-fonts org.gnome.font-viewer org.gnome.FontManager font-viewer fonts font-manager org.gnome.Characters gnome-characters gucharmap accessories-character-map kfontview fontforge'),
 ('preferences-desktop-notification', A, 'preferences-desktop-notification preferences-system-notifications cs-notifications notifications'),
 ('preferences-system-power', A, 'preferences-system-power cs-power power preferences-desktop-energy'),
 ('system-shutdown', A, 'system-shutdown system-log-out gnome-logout gnome-shutdown xfsm-shutdown'),
 ('gnome-boxes', A, 'gnome-boxes org.gnome.Boxes virt-manager org.virt_manager.virt-manager virtualbox-generic virtual-machine aqemu quickemu'),
 ('help-browser', A, 'help-browser system-help org.gnome.Yelp yelp gnome-help khelpcenter help-app help-faq'),
 ('help-tips', A, 'help-tips org.gnome.Tour gnome-tour mintwelcome cs-tips tips ktip'),
 ('emblem-favorite', A, 'preferences-desktop-favorites bookmarks'),
 ('torrent', A, 'transmission torrent-client org.gnome.Fragments de.haeckerfelix.Fragments deluge ktorrent org.kde.ktorrent'),
 ('folder-downloads-app', A, 'download-manager uget persepolis motrix parabolic org.nickvision.tubeconverter kget com.github.unrud.VideoDownloader warpinator org.x.Warpinator nitroshare'),
 ('applications-development', A, 'org.gnome.Builder gnome-builder org.gnome.Glade glade geany org.geany.Geany anjuta kdevelop bless org.gnome.Meld meld org.gnome.Devhelp devhelp ide'),
 ('gnome-chess', A, 'gnome-chess org.gnome.Chess pychess chess knights'),
 ('applications-games', A, 'org.gnome.Mines org.gnome.Mahjongg game-launcher org.gnome.TwentyFortyEight org.gnome.Tali gnome-tali aisleriot'),
 ('applications-education', A, 'gcompris-qt preferences-desktop-education'),
 ('applications-science', A, ' avogadro gnome-chemistry'),
 # file managers: a folder-like object everybody recognises
 ('folder-open', A, 'system-file-manager file-manager org.gnome.Nautilus nautilus nemo thunar org.xfce.thunar Thunar pcmanfm caja dolphin org.kde.dolphin cs-nemo'),
 # ---- categories
 ('applications-development', C, 'applications-development applications-programming'),
 ('applications-games', C, 'applications-games applications-arcade applications-board applications-strategy'),
 ('applications-graphics', C, 'applications-graphics applications-painting'),
 ('applications-internet', C, 'applications-internet applications-webapps'),
 ('applications-office', C, 'applications-office'),
 ('applications-science', C, 'applications-science'),
 ('applications-education', C, 'applications-education'),
 ('applications-engineering', C, 'applications-engineering applications-electronics'),
 ('applications-utilities', C, 'applications-utilities applications-accessories'),
 ('applications-finance', C, 'applications-finance'),
 ('multimedia-audio-player', C, 'applications-multimedia applications-audio'),
 ('preferences-system', C, 'applications-system preferences-system preferences-desktop preferences-other xfce-system-settings cs-cat-prefs'),
 ('preferences-desktop-theme', C, 'cs-cat-appearance preferences-desktop-personal'),
 ('computer-laptop', C, 'cs-cat-hardware preferences-devices'),
 ('system-lock-screen', C, 'cs-cat-admin'),
 ('package-x-generic', C, 'applications-other'),
 ('help-browser', C, 'system-help'),
 # ---- status and emblems
 ('dialog-error', S, 'dialog-error gtk-dialog-error error process-stop'),
 ('dialog-information', S, 'dialog-information gtk-dialog-info info'),
 ('dialog-question', S, 'dialog-question gtk-dialog-question'),
 ('dialog-warning', S, 'dialog-warning gtk-dialog-warning security-low'),
 ('emblem-default', S, ' security-ok'),
 ('emblem-default', E, 'emblem-default emblem-ok emblem-checked'),
 ('emblem-favorite', E, 'emblem-favorite emblem-new'),
 ('dialog-warning', E, 'emblem-important'),
 ('preferences-system', E, 'emblem-system'),
 ('system-lock-screen', E, 'emblem-readonly emblem-locked'),
 ('camera-photo', E, 'emblem-photos'),
 ('internet-mail', E, 'emblem-mail'),
 # ---- file types
 ('mime-blank', M, 'empty application-x-zerosize inode-x-generic'),
 ('mime-text', M, 'text-x-generic text-plain gtk-file text-x-preview text-x-readme text-x-log text-x-markdown text-markdown text-x-changelog text-x-authors text-x-copying text-x-install document txt text-x-tex text-x-nfo'),
 ('mime-word', M, 'x-office-document application-vnd.oasis.opendocument.text application-vnd.oasis.opendocument.text-template application-msword application-vnd.openxmlformats-officedocument.wordprocessingml.document application-rtf text-rtf text-richtext application-x-abiword libreoffice-oasis-text libreoffice-text'),
 ('mime-sheet', M, 'x-office-spreadsheet application-vnd.oasis.opendocument.spreadsheet application-vnd.ms-excel application-vnd.openxmlformats-officedocument.spreadsheetml.sheet text-csv text-spreadsheet application-x-gnumeric libreoffice-oasis-spreadsheet libreoffice-spreadsheet'),
 ('mime-slides', M, 'x-office-presentation application-vnd.oasis.opendocument.presentation application-vnd.ms-powerpoint application-vnd.openxmlformats-officedocument.presentationml.presentation libreoffice-oasis-presentation'),
 ('mime-draw', M, 'x-office-drawing application-vnd.oasis.opendocument.graphics image-svg+xml image-svg+xml-compressed application-postscript image-x-eps application-illustrator'),
 ('mime-pdf', M, 'application-pdf gnome-mime-application-pdf x-office-pdf'),
 ('mime-image', M, 'image-x-generic image image-jpeg image-png image-gif image-bmp image-tiff image-webp image-heif image-avif image-x-xcf image-vnd.adobe.photoshop image-x-adobe-dng'),
 ('mime-audio', M, 'audio-x-generic audio audio-mpeg audio-ogg audio-flac audio-x-flac audio-x-wav audio-mp4 audio-aac audio-midi audio-x-mpegurl audio-x-playlist audio-vorbis audio-opus'),
 ('mime-video', M, 'video-x-generic video video-mp4 video-mpeg video-x-matroska video-webm video-x-msvideo video-quicktime video-ogg'),
 ('mime-code', M, 'text-x-source text-x-c text-x-csrc text-x-c++ text-x-c++src text-x-chdr text-x-c++hdr text-x-python text-x-python3 application-x-python text-x-java application-javascript text-javascript application-json text-rust text-x-go text-x-lua application-x-ruby text-x-css text-css application-x-php text-x-vala text-x-cmake text-x-patch text-x-makefile'),
 ('mime-html', M, 'text-html application-xhtml+xml application-xml text-xml text-x-opml application-rss+xml'),
 ('mime-script', M, 'text-x-script application-x-shellscript text-x-shellscript application-x-perl application-x-msdos-batch'),
 ('mime-script', M, 'application-x-executable application-x-executable-script application-x-sharedlib application-x-object application-x-ms-dos-executable application-x-msdownload application-vnd.appimage application-x-pie-executable'),
 ('mime-font', M, 'font-x-generic font-ttf font-otf font-woff application-x-font-ttf application-x-font-otf application-x-font-type1'),
 ('mime-conf', M, 'text-x-ini application-toml application-yaml application-x-yaml text-x-systemd-unit application-x-desktop text-x-kdl application-x-config text-x-config'),
 ('mime-data', M, 'application-x-sqlite3 application-vnd.sqlite3 application-sql application-vnd.oasis.opendocument.database application-x-kdbx libreoffice-database'),
 ('mime-iso', M, 'application-x-cd-image application-x-iso9660-image application-x-raw-disk-image application-x-qemu-disk application-x-virtualbox-vdi application-x-cue'),
 ('mime-unknown', M, 'unknown application-octet-stream'),
 ('mime-ebook', M, 'application-epub+zip application-x-mobipocket-ebook application-x-fictionbook+xml'),
 ('mime-cert', M, 'application-certificate application-pgp-encrypted application-pgp-keys application-pgp-signature application-x-x509-ca-cert text-x-pem'),
 ('package-x-generic', M, 'package-x-generic package application-x-archive application-zip application-x-tar application-x-compressed-tar application-gzip application-x-gzip application-x-bzip application-x-bzip-compressed-tar application-x-bzip2 application-x-xz application-x-xz-compressed-tar application-x-zstd-compressed-tar application-zstd application-x-7z-compressed application-x-rar application-vnd.rar application-x-rpm application-x-deb application-vnd.debian.binary-package application-vnd.flatpak application-vnd.flatpak.ref application-x-java-archive'),
]

def master(n):
    a = np.fromfile(f'{RAW}{n}.rgba', 'u1'); w = int((a.size/4)**.5)
    return a.reshape(w, w, 4)

def resize(a, s):
    f = a.astype('f4')/255; f[..., :3] *= f[..., 3:]            # premultiplied, no dark fringes
    ch = [np.asarray(Image.fromarray(f[..., i]).resize((s, s), Image.LANCZOS if s < a.shape[0] else Image.NEAREST)) for i in range(4)]
    f = np.stack(ch, -1).clip(0, 1); al = f[..., 3:]
    f[..., :3] = np.where(al > 1/255, f[..., :3]/np.maximum(al, 1e-4), 0).clip(0, 1)
    im = Image.fromarray((f*255+.5).astype('u1'), 'RGBA')
    if s <= 48:                                                  # small sizes: crisper colour
        r, g, b, al = im.split(); rgb = Image.merge('RGB', (r, g, b)).filter(ImageFilter.UnsharpMask(.6, 55 if s > 24 else 80, 0))
        im = Image.merge('RGBA', (*rgb.split(), al))
    return im

def main():
    have = {f[:-5] for f in os.listdir(RAW) if f.endswith('.rgba')}
    shutil.rmtree(OUT, ignore_errors=True)
    used, seen, links = set(), {}, 0
    ctxs = sorted({c for _, c, _ in MAP})
    for s in SIZES:
        for c in ctxs: os.makedirs(f'{OUT}/{s}x{s}/{c}', exist_ok=True)
    cache, first = {}, {}
    for m, c, al in MAP:
        if m not in have: sys.exit(f'missing render: {m}')
        used.add(m); names = list(dict.fromkeys(al.split()))
        for n in names:
            if (c, n) in seen: sys.exit(f'duplicate name {c}/{n}: {m} and {seen[c, n]}')
            seen[c, n] = m
        if m not in cache: cache[m] = {s: resize(master(m), s) for s in SIZES}
        for s in SIZES:
            d = f'{OUT}/{s}x{s}/{c}/'
            real = d+(m if m in names else names[0])+'.png'
            if (m, s) in first: os.symlink('../'+first[m, s], real)
            else: cache[m][s].save(real); first[m, s] = real[len(f'{OUT}/{s}x{s}/'):]
            for n in names:
                p = d+n+'.png'
                if not os.path.lexists(p): os.symlink(os.path.basename(real), p); links += s == 48
    if have-used: print('unused renders:', sorted(have-used))
    L = ['[Icon Theme]', 'Name=Vetrina', 'Comment=Photographic icons rendered as real objects in a studio',
         'Comment[it]=Icone fotografiche: oggetti veri in luce da studio', 'Inherits=Mint-Y,Adwaita,gnome,hicolor', 'Example=folder']
    dirs, sec = [], []
    cn = {P: 'Places', D: 'Devices', A: 'Applications', M: 'MimeTypes', C: 'Categories', S: 'Status', E: 'Emblems'}
    for s in SIZES:
        for c in ctxs:
            dirs.append(f'{s}x{s}/{c}')
            t = f'Type=Scalable\nMinSize=129\nMaxSize=512' if s >= 256 else 'Type=Threshold\nThreshold=2'
            if s == 512: t = 'Type=Scalable\nMinSize=257\nMaxSize=1024'
            if s == 256: t = 'Type=Scalable\nMinSize=129\nMaxSize=256'
            sec.append(f'\n[{s}x{s}/{c}]\nSize={s}\nContext={cn[c]}\n{t}')
    L.append('Directories='+','.join(dirs))
    open(OUT+'/index.theme', 'w').write('\n'.join(L+sec)+'\n')
    print(len(used), 'objects,', len({n for _, n in seen}), 'icon names')
if __name__ == '__main__': main()
