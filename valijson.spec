# header-only library
%global debug_package %{nil}

%bcond tests 1

Name:           valijson
Version:        1.1.5
Release:        %autorelease
Summary:        Header-only JSON Schema validation library for Modern C++

%global forgeurl0 https://github.com/tristanpenman/valijson
%global forgeurl1 https://github.com/json-schema-org/JSON-Schema-Test-Suite
# Use the same commit upstream uses in the submodule, otherwise some
# tests may fail.
%global tag1 7ab81c077a6ff1bcf8d3c35b7209e1b402d465de
%forgemeta -a

# valijson is distributed under BSD-2-Clause license.
# The test suite (Source1) is MIT, but not shipped with the binary RPM.
License:        BSD-2-Clause
URL:            %forgeurl
Source0:        %forgesource0
Source1:        %forgesource1
# Use system libraries and tools where available.
# Don't use or ship `json11`. It has been retired upstream.
# Downstream only patch
Patch:          thirdparty_cleanup.patch

# https://fedoraproject.org/wiki/Changes/EncourageI686LeafRemoval
ExcludeArch:    %{ix86}

BuildRequires:  cmake
# cURLpp is required in examples/remote_resolution_url.cpp
BuildRequires:  curlpp-devel
BuildRequires:  gcc-c++
%if %{with tests}
BuildRequires:  boost-devel
BuildRequires:  cmake(gtest)
BuildRequires:  cmake(jsoncpp)
BuildRequires:  cmake(nlohmann_json)
BuildRequires:  cmake(pocojson)
BuildRequires:  cmake(qt5core)
BuildRequires:  cmake(rapidjson)
BuildRequires:  cmake(yaml-cpp)
BuildRequires:  picojson-devel
%endif

%global _description %{expand:
Valijson provides a simple validation API that allows you to load JSON Schemas,
and validate documents loaded by one of several supported parser libraries. A
compiler with full C++17 support is required.

The goal of this project is to support validation of all constraints available
in JSON Schema v7, while being competitive with the performance of a
hand-written schema validator.}

%description %_description

%package devel

Summary:        Header files for %{name}
Provides:       valijson-static = %{version}-%{release}
# For tracking purposes like e.g. https://src.fedoraproject.org/rpms/mfem
# provides bundled(catch2)
Provides:       bundled(JSON-Schema-Test-Suite)
BuildArch: noarch

%description devel
%{summary}

%prep
%forgeautosetup -p1

# Remove bundled libs (git submodule stubs)
rm -rfv thirdparty/*

# Install test data
tar xzf %{SOURCE1} -C thirdparty
mv -v thirdparty/JSON-Schema-Test-Suite-%{tag1}/ thirdparty/JSON-Schema-Test-Suite/

%conf
%cmake \
  -DCMAKE_BUILD_TYPE=Release \
  -Dvalijson_EXCLUDE_JSON11=1 \
  -Dvalijson_BUILD_EXAMPLES=1 \
  -Dvalijson_BUILD_TESTS=%{with tests}

%build
%cmake_build

%install
%cmake_install

%if %{with tests}
%check
pushd %{_vpath_builddir}
./test_suite
popd
%endif

%files devel
%doc Authors README.md examples
%license LICENSE
%{_includedir}/%{name}
%{_datadir}/cmake/%{name}

%changelog
* Mon Nov 30 2026 Alexey Savchkov <alexdev@mail.ee> - 1.1.5
- Update the patch for v1.1.5
