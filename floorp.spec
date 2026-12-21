%undefine _debugsource_packages

%ifarch x86_64 znver1
%bcond_without pgo
%else
%bcond_with pgo
%endif
%bcond_with lto

%global __provides_exclude_from ^%{_libdir}/%{name}/.*\.so.*$
%global __requires_exclude_from ^%{_libdir}/%{name}/.*\.so.*$

%define uname Floorp
%define runtime_dir Floorp-Runtime
# runtime_release version is listed in floorp-runtime.lock.json
%define runtime_release daily-1240
# Epoch baked into vendor.js (search-telemetry-v2.last_check). Set per release.
%define vendor_ts 1735689600

Name:		floorp
Version:	12.21.6
Release:	1
Summary:	Firefox-based web browser focused on performance and customizability
Group:		Networking/WWW
License:	MPL-2.0
URL:		https://floorp.app/
Source0:	https://github.com/Floorp-Projects/Floorp/archive/refs/tags/v%{version}.tar.gz#/%{name}-%{version}.tar.gz
Source1:	https://github.com/Floorp-Projects/Floorp-Runtime/archive/refs/tags/%{runtime_release}.tar.gz
Source2:    %{name}-%{version}-deno-cache.tar.xz
# Generating Source2 (offline deno cache), on a NETWORKED machine:
#   extract both source tarballs as siblings under one dir
#   cd Floorp-Runtime-daily-VER
#   rsync -aL --mkpath ../Floorp-VERSION/ noraneko/
#   cd noraneko
#   export DENO_DIR="$PWD/../deno-cache"    (relative to runtime dir)
#   deno install --allow-scripts
# target platform for the ABF aarch64 builder — same DENO_DIR, adds arm64 tarballs
#   deno install --allow-scripts --os=linux --arch=arm64
#   cd ..
#   tar -cJvf floorp-VERSION-deno-cache.tar.xz deno-cache
# place new archive alongside spec file and other sources
Source3:    %{name}.desktop
#Source10-12	https://github.com/Floorp-Projects/Floorp-core.git
# from Floorp-core/apis
Source10:        api-mozilla-key
Source11:        api-google-location-service-key
Source12:        api-google-safe-browsing-key

BuildRequires:	rust-packaging
BuildRequires:	cbindgen
BuildRequires:  rustfmt
BuildRequires:	clang
BuildRequires:	deno
BuildRequires:	diffutils
BuildRequires:	git
BuildRequires:  make
BuildRequires:	imake
BuildRequires:  pkgconfig(jack)
BuildRequires:  pkgconfig(alsa)
BuildRequires:  pkgconfig(webrtc-audio-processing-1)
BuildRequires:  pkgconfig(libffi)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gtk+-3.0)
BuildRequires:  pkgconfig(libjpeg)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(vpx)
#BuildRequires:  pkgconfig(nspr)
#BuildRequires:  pkgconfig(nss)
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libpulse)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(libwebp)
BuildRequires:  pkgconfig(xt)
BuildRequires:  pkgconfig(libevent)
BuildRequires:  pkgconfig(pango)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(dav1d)
BuildRequires:  pkgconfig(icu-i18n)
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(aom)
BuildRequires:  pkgconfig(xfixes)
BuildRequires:  pkgconfig(xrandr)
BuildRequires:  pkgconfig(xcomposite)
BuildRequires:  pkgconfig(xcursor)
BuildRequires:  pkgconfig(xdamage)
BuildRequires:  pkgconfig(xi)
BuildRequires:  lld
BuildRequires:  llvm
BuildRequires:  mercurial
BuildRequires:  mesa
BuildRequires:  nasm
BuildRequires:  nodejs
BuildRequires:  python
BuildRequires:  python%{pyver}dist(setuptools)
BuildRequires:  python%{pyver}dist(pyyaml)
BuildRequires:  python%{pyver}dist(psutil)
BuildRequires:  rsync
BuildRequires:  unzip
BuildRequires:  wasi-compiler-rt
BuildRequires:  wasi-libc
BuildRequires:  wasi-libcxx
BuildRequires:  yasm
BuildRequires:  zip
BuildRequires:  zlib
%if %{with pgo}
BuildRequires:  dbus
BuildRequires:  dbus-daemon
BuildRequires:	x11-server-xvfb
%endif


Requires:	ffmpeg
Requires:	%mklibname gtk3_0
Requires:	zlib

Recommends:	hunspell-dictionary
Recommends:	libnotify
Recommends:	networkmanager
Recommends:	speech-dispatcher
Recommends:	xdg-desktop-portal

%description
Firefox-based web browser focused on performance and customizability.

%prep
mkdir -p mozbuild
%setup -q -n %{uname}-%{version}
tar -xf %{S:1} -C %{_builddir}
tar -xf %{S:2} -C %{_builddir}
rsync -aL --mkpath %{_builddir}/%{uname}-%{version}/ %{_builddir}/%{runtime_dir}-%{runtime_release}/noraneko/
rsync -aL --mkpath %{_builddir}/%{runtime_dir}-%{runtime_release}/.github/assets/branding/ %{_builddir}/%{runtime_dir}-%{runtime_release}/browser/branding/
cp %{S:10} %{S:11} %{S:12} %{_builddir}/
test -f %{_builddir}/%{runtime_dir}-%{runtime_release}/noraneko/package.json \
|| { echo "ERROR: noraneko overlay missing"; exit 1; }

cat > mozconfig << END
ac_add_options --enable-application=browser
ac_add_options --disable-artifact-builds
mk_add_options MOZ_OBJDIR=%{_builddir}/%{runtime_dir}-%{runtime_release}/obj-artifact-build-output

ac_add_options --prefix=/usr
ac_add_options --enable-release
ac_add_options --enable-hardening
ac_add_options --enable-rust-simd
ac_add_options --enable-linker=lld
ac_add_options --disable-elf-hack
ac_add_options --disable-bootstrap
# Build with wasi-libcxx to enable sandboxing
# ac_add_options --without-wasm-sandboxed-libraries
ac_add_options --with-wasi-sysroot=/usr/wasm32-wasip1

# Branding
ac_add_options --with-app-basename=Floorp
ac_add_options --with-app-name=%{name}
ac_add_options --with-branding=browser/branding/%{name}-official
ac_add_options --enable-update-channel=nightly
ac_add_options --with-distribution-id=org.openmandriva
ac_add_options --with-unsigned-addon-scopes=app,system
ac_add_options --allow-addon-sideload
export MOZ_APP_NAME=%{name}
export MOZ_APP_REMOTINGNAME=%{name}
MOZ_REQUIRE_SIGNING=

# Keys
ac_add_options --with-mozilla-api-keyfile="%{_builddir}/api-mozilla-key"
ac_add_options --with-google-location-service-api-keyfile="%{_builddir}/api-google-location-service-key"
ac_add_options --with-google-safebrowsing-api-keyfile="%{_builddir}/api-google-safe-browsing-key"

# Features
ac_add_options --enable-alsa
ac_add_options --enable-jack
ac_add_options --enable-jxl
ac_add_options --enable-proxy-bypass-protection
ac_add_options --enable-pulseaudio
ac_add_options --enable-sandbox
ac_add_options --enable-unverified-updates
ac_add_options --enable-webrtc
ac_add_options --disable-crashreporter
ac_add_options --disable-default-browser-agent
ac_add_options --disable-parental-controls
ac_add_options --disable-tests
ac_add_options --disable-updater

# Disables Telemetry by Default
mk_add_options MOZ_DATA_REPORTING=0
mk_add_options MOZ_SERVICES_HEALTHREPORT=0
mk_add_options MOZ_TELEMETRY_REPORTING=0

# Debugging
ac_add_options --disable-debug
ac_add_options --disable-debug-symbols
ac_add_options --disable-debug-js-modules
ac_add_options --enable-strip
ac_add_options --enable-install-strip
export STRIP_FLAGS="--strip-debug --strip-unneeded"

# Optimization
ac_add_options --enable-optimize
ac_add_options OPT_LEVEL="2"
ac_add_options RUSTC_OPT_LEVEL="2"

# Other
export AR=llvm-ar
export CC=clang
export CXX=clang++
export NM=llvm-nm
export RANLIB=llvm-ranlib

# System packages
ac_add_options --with-system-av1
ac_add_options --with-system-icu
ac_add_options --with-system-libevent
ac_add_options --with-system-png
ac_add_options --with-system-ffi
ac_add_options --with-system-gbm
ac_add_options --with-system-jpeg
ac_add_options --with-system-libdrm
ac_add_options --with-system-libvpx
#ac_add_options --with-system-nspr
#ac_add_options --with-system-nss
ac_add_options --with-system-pipewire
ac_add_options --with-system-pixman
ac_add_options --with-system-webp
ac_add_options --with-system-zlib
END
# Set architecture specific options
%ifarch x86_64 znver1
    cat >> mozconfig << END
ac_add_options --enable-eme=widevine
END
%endif
%if %{with lto}
    cat >> mozconfig << END
ac_add_options --enable-lto=cross,full
END
%endif

# skip mach's global 'pip check'. In system-package mode it validates
# the WHOLE system Python env; unrelated pre-installed packages abort the build.
sed -i '/^def _assert_pip_check(/a\
    import os as _os\
    if _os.environ.get("MOZ_SKIP_PIP_CHECK"):\
        return' %{_builddir}/%{runtime_dir}-%{runtime_release}/python/mach/mach/site.py

# libc++ (clang 23 era) removed transitive <ios> includes;
# hunspell's csutil.hxx relies on one when built for wasm
cd %{_builddir}/%{runtime_dir}-%{runtime_release}
sed -i '0,/^#include/s//#include <ios>\n#include/' extensions/spellcheck/hunspell/src/csutil.hxx


%build
export MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE=system
export MOZ_SKIP_PIP_CHECK=1
export MOZBUILD_STATE_PATH=%{_builddir}/mozbuild
export MOZ_NOSPAM=1
export MOZ_BUILD_DATE="$(date -u +%%Y%%m%%d%%H%%M%%S)"

cd %{_builddir}/%{runtime_dir}-%{runtime_release}
CFLAGS=$(printf '%s' "$CFLAGS" | sed 's/-fexceptions//g')
CXXFLAGS=$(printf '%s' "$CXXFLAGS" | sed 's/-fexceptions//g')
export CFLAGS CXXFLAGS

# LTO/PGO needs more open files
ulimit -n 4096
%if %{with pgo}
# PKGBUILD: _build_pgo && !_build_artifact_mode.
# NOTE: the PKGBUILD's _build_pgo_reuse cached merged.profdata/jarlog in $SRCDEST;
# rpmbuild has no persistent source dir, so the profile is regenerated every build.
echo "Building instrumented browser..."
cat > .mozconfig %{_builddir}/%{uname}-%{version}/mozconfig - << END
ac_add_options --enable-profile-generate=cross
export MOZ_ENABLE_FULL_SYMBOLS=1
ac_add_options --enable-official-branding
END

./mach build --priority normal
./mach package

# PKGBUILD: _build_pgo_xvfb ? xvfb-run : wlheadless-run -> always xvfb-run
env LLVM_PROFDATA=llvm-profdata \
    JARLOG_FILE=%{_builddir}/%{runtime_dir}-%{runtime_release}/jarlog \
    LIBGL_ALWAYS_SOFTWARE=true \
    dbus-run-session \
    xvfb-run -s "-screen 0 1920x1080x24 -nolisten local" \
    -- ./mach python build/pgo/profileserver.py

# preserve the profile; the objdir is about to be clobbered
mkdir -p %{_builddir}/pgo
PGO_PROFILE=$(find obj-artifact-build-output . -maxdepth 3 \
                  -name merged.profdata -print -quit)
test -n "$PGO_PROFILE" -a -f "$PGO_PROFILE" \
    || { echo "ERROR: profileserver.py did not produce merged.profdata" >&2; exit 1; }
mv "$PGO_PROFILE" %{_builddir}/pgo/merged.profdata
test -s %{_builddir}/pgo/merged.profdata \
    || { echo "ERROR: merged.profdata is empty" >&2; exit 1; }
test -s %{_builddir}/%{runtime_dir}-%{runtime_release}/jarlog \
    || { echo "ERROR: jarlog missing or empty" >&2; exit 1; }

echo "Removing instrumented browser..."
rm -rf obj-artifact-build-output

# Prepare to rebuild (PKGBUILD only appended these when merged.profdata/jarlog existed;
# after the profile run above they always do)
cat > .mozconfig %{_builddir}/%{uname}-%{version}/mozconfig - << END
ac_add_options --enable-profile-use=cross
ac_add_options --with-pgo-profile-path=%{_builddir}/pgo/merged.profdata
ac_add_options --with-pgo-jarlog=%{_builddir}/%{runtime_dir}-%{runtime_release}/jarlog
END
%else
cat > .mozconfig %{_builddir}/%{uname}-%{version}/mozconfig
%endif

# floorp patches 1/3 (moz.configure.patch handled separately below —
# git apply trips on this snapshot's context; sed replicates its effect)
for i in .github/patches/upstream/*.patch; do
    case "$i" in *moz.configure.patch) continue ;; esac
    git apply --ignore-space-change --ignore-whitespace "$i" || true
done

# Effect of .github/patches/upstream/moz.configure.patch: Floorp supplies its
# own MOZ_APP_VENDOR implies, so the stock "Mozilla" one must be disabled.
sed -i 's|^imply_option("MOZ_APP_VENDOR", "Mozilla")|# imply_option("MOZ_APP_VENDOR", "Mozilla")|' \
    browser/moz.configure
grep -q '^# imply_option("MOZ_APP_VENDOR", "Mozilla")' browser/moz.configure \
    || { echo "ERROR: could not neutralize MOZ_APP_VENDOR imply_option in browser/moz.configure"; exit 1; }

# Tell deno where the cache is
export DENO_DIR="%{_builddir}/deno-cache"
cd %{_builddir}/%{runtime_dir}-%{runtime_release}/noraneko
CI=true deno install --allow-scripts --cached-only
CI=true deno task feles-build misc writeVersion
NODE_ENV=production CI=true deno task feles-build build --phase before-mach
cd %{_builddir}/%{runtime_dir}-%{runtime_release}

# floorp patches 2/3
for i in .github/patches/packaging/*.patch; do
    [ -e "$i" ] || { [ -e ".github/patches/packaging" ] || continue; break; }
    echo "Applying $i"
    git apply --ignore-space-change --ignore-whitespace "$i"
done

floorp_ver=$(cat noraneko/static/gecko/config/version.txt)
firefoxf_ver=$(sed -E -e 's&^.*@&&' browser/config/version.txt)
echo "${floorp_ver}@${firefoxf_ver}" | tee "browser/config/"{version,version_display}.txt

# mozbuild restricts MOZ_APP_VENDOR/UA_NAME/PROFILE to the 'implied' origin;
# drop the branding configure.sh assignments and append Floorp's own implies.
sed -i -e '/^MOZ_APP_VENDOR=/d' \
       -e '/^MOZ_APP_UA_NAME=/d' \
       -e '/^MOZ_APP_PROFILE=/d' \
    browser/branding/*/configure.sh

grep -q 'imply_option' .github/assets/config/moz.configure \
    || { echo "ERROR: Floorp assets moz.configure missing or empty"; exit 1; }
tail -n +1 .github/assets/config/moz.configure >> browser/moz.configure

./mach build --priority normal

# missing on install
cp noraneko/_dist/buildid2 obj-artifact-build-output/dist/bin/browser

cd %{_builddir}/%{runtime_dir}-%{runtime_release}/noraneko
CI=true deno task feles-build build --phase after-mach
cd %{_builddir}/%{runtime_dir}-%{runtime_release}
rsync -aL obj-artifact-build-output/ obj-artifact-build-output_new/
rm -rf obj-artifact-build-output_old
mv obj-artifact-build-output obj-artifact-build-output_old
mv obj-artifact-build-output_new obj-artifact-build-output

# --- Deliver noraneko UI into dist/bin ---
# feles-build's after-mach no longer mounts the built UI (Injector.run /
# createManifest were moved into upstream's package.yml workflow); replicate
# Injector.run("production") here, dereferencing _dist/noraneko's symlinks.
DIST=obj-artifact-build-output/dist/bin
rsync -aL noraneko/_dist/noraneko/ $DIST/noraneko-devdir/
cat > $DIST/noraneko-devdir/noraneko.manifest << END
content noraneko content/ contentaccessible=yes
content noraneko-startup startup/ contentaccessible=yes
content noraneko-skin skin/ contentaccessible=yes
resource noraneko resource/ contentaccessible=yes
content noraneko-pages-aboutdialog pages-aboutDialog/ contentaccessible=yes
override chrome://browser/content/aboutDialog.xhtml chrome://noraneko-pages-aboutdialog/content/aboutDialog.html
override chrome://branding/locale/brand.properties resource:///chrome/en-US/locale/branding/brand.properties
content noraneko-newtab pages-newtab/ contentaccessible=yes
content noraneko-welcome pages-welcome/ contentaccessible=yes
content noraneko-notes pages-notes/ contentaccessible=yes
content noraneko-modal-child pages-modal-child/ contentaccessible=yes
content noraneko-settings pages-settings/ contentaccessible=yes
content noraneko-profile-manager pages-profile-manager/ contentaccessible=yes
END
grep -q 'manifest noraneko-devdir/noraneko.manifest' $DIST/chrome.manifest || \
    echo 'manifest noraneko-devdir/noraneko.manifest' >> $DIST/chrome.manifest

# floorp patches 3/3 — these patch the built dist tree (paths like moz-src/...),
# not the Gecko source tree. $DIST was set in the UI-delivery step above.
DIST_ABS="$(cd "$DIST" && pwd)"
export GIT_CEILING_DIRECTORIES="$(dirname "$DIST_ABS")"

PATCHDIR="$(pwd)/noraneko/tools/patches"
echo "--- noraneko patch target check:"
ls -l "$DIST/moz-src/browser/components/BrowserGlue.sys.mjs"
for p in "$PATCHDIR"/*.patch; do
    echo "--- applying ${p##*/}"
    missing=""
    for f in $(cd "$DIST" && git apply -p1 --numstat "$p" 2>/dev/null | awk '{print $3}'); do
        [ -e "$DIST/$f" ] || missing="$missing $f"
    done
    if [ -n "$missing" ]; then
        echo "    skipped, target not in this build:$missing"
        continue
    fi
    if (cd "$DIST" && git apply -p1 --whitespace=nowarn "$p"); then
        continue
    fi
    if (cd "$DIST" && git apply -p1 --reverse --check "$p") >/dev/null 2>&1; then
        echo "    already applied, skipping"
        continue
    fi
    echo "ERROR: noraneko patch failed to apply: ${p##*/}" >&2
    exit 1
done

BG="$DIST/moz-src/browser/components/BrowserGlue.sys.mjs"
grep -n 'NORA INJECT START' "$BG" \
    || { echo "ERROR: Floorp startup import missing from BrowserGlue" >&2; exit 1; }

bash noraneko/static/gecko/pref/override.sh obj-artifact-build-output/dist/bin/browser/defaults/preferences/firefox.js

%install
cd %{_builddir}/%{runtime_dir}-%{runtime_release}
# mach install repacks through package-manifest.in and drops files the
# injector/pipeline added; upstream packages dist/bin directly, so do the same.
install -d -m 0755 %{buildroot}%{_prefix}/lib/%{name}
rsync -a --exclude '.mkdir.done' --exclude 'dependentlibs.list.gtest' \
         --exclude 'libxul.so-gdb.py' --exclude '.lldbinit' \
         obj-artifact-build-output/dist/bin/ \
         %{buildroot}%{_prefix}/lib/%{name}/
install -d -m 0755 %{buildroot}%{_bindir}
ln -s %{_prefix}/lib/%{name}/%{name} %{buildroot}%{_bindir}/%{name}

install -d -m 0755 %{buildroot}%{_prefix}/lib/%{name}/browser/defaults/preferences
chmod 0644 %{buildroot}%{_prefix}/lib/%{name}/browser/defaults/preferences/firefox.js
cat > %{buildroot}%{_prefix}/lib/%{name}/browser/defaults/preferences/vendor.js << END
// Use LANG environment variable to choose locale
pref("intl.locale.requested", "");

// Use system-provided dictionaries
pref("spellchecker.dictionary_path", "/usr/share/hunspell");

// Disable default browser checking.
pref("browser.shell.checkDefaultBrowser", false);

// Don't disable extensions in the application directory
pref("extensions.autoDisableScopes", 11);

// Enable GNOME Shell search provider
pref("browser.gnome-search-provider.enabled", true);

// Enable JPEG XL images
pref("image.jxl.enabled", true);

// Prevent about:config warning
pref("browser.aboutConfig.showWarning", false);

// Prevent telemetry notification (epoch baked per release; was date +%s in PKGBUILD)
pref("services.settings.main.search-telemetry-v2.last_check", %{vendor_ts});
END

install -d -m 0755 %{buildroot}%{_prefix}/lib/%{name}/distribution
cat > %{buildroot}%{_prefix}/lib/%{name}/distribution/distribution.ini << END
[Global]
id=openmandriva
version=rolling
about=Floorp for OpenMandriva

[Preferences]
app.distributor=openmandriva
app.distributor.channel=%{name}
app.partner.openmandriva=openmandriva
END

install -d -m 0755 %{buildroot}%{_datadir}/gnome-shell/search-providers
cat > %{buildroot}%{_datadir}/gnome-shell/search-providers/%{name}.search-provider.ini << END
[Shell Search Provider]
DesktopId=%{name}.desktop
BusName=org.mozilla.%{name}.SearchProvider
ObjectPath=/org/mozilla/%{name}/SearchProvider
Version=2
END

# Replace duplicate binary
ln -sf %{name} %{buildroot}%{_prefix}/lib/%{name}/%{name}-bin

mkdir %{buildroot}%{_datadir}/applications
install -m 0644 %{S:3} %{buildroot}%{_datadir}/applications/%{name}.desktop

install -d -m 0755 %{buildroot}%{_iconsdir}/hicolor/256x256/apps
install -m 0644 browser/branding/floorp-official/default256.png \
    %{buildroot}%{_iconsdir}/hicolor/256x256/apps/%{name}.png

for i in 16 32 48 64 128; do
    install -d -m 0755 %{buildroot}%{_iconsdir}/hicolor/${i}x${i}/apps
    ln -sf %{_prefix}/lib/%{name}/browser/chrome/icons/default/default${i}.png \
        %{buildroot}%{_iconsdir}/hicolor/${i}x${i}/apps/%{name}.png
done

%files
%license LICENSE
%{_bindir}/%{name}
%{_prefix}/lib/%{name}
%{_datadir}/applications/%{name}.desktop
%{_datadir}/gnome-shell/search-providers/%{name}.search-provider.ini
%{_iconsdir}/hicolor/256x256/apps/%{name}.png
%{_iconsdir}/hicolor/16x16/apps/%{name}.png
%{_iconsdir}/hicolor/32x32/apps/%{name}.png
%{_iconsdir}/hicolor/48x48/apps/%{name}.png
%{_iconsdir}/hicolor/64x64/apps/%{name}.png
%{_iconsdir}/hicolor/128x128/apps/%{name}.png
