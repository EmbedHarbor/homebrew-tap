class Ehbom < Formula
  desc "Validate, repair and recheck software bills of materials offline"
  homepage "https://github.com/EmbedHarbor/ehbom"
  version "0.1.0"
  license "Apache-2.0"

  on_macos do
    on_arm do
      url "https://github.com/EmbedHarbor/ehbom/releases/download/v0.1.0/ehbom-0.1.0-darwin-arm64.tar.gz"
      sha256 "a073f8812f31f5ce2d9365b7446a3231357bcd51ad1a0cc4091317b7b921ea49"
    end
    on_intel do
      url "https://github.com/EmbedHarbor/ehbom/releases/download/v0.1.0/ehbom-0.1.0-darwin-amd64.tar.gz"
      sha256 "296a6c1fcfcec3fa3974a1e51459168ad35310e10aaaf429bc74349d068bfd83"
    end
  end

  on_linux do
    on_arm do
      url "https://github.com/EmbedHarbor/ehbom/releases/download/v0.1.0/ehbom-0.1.0-linux-arm64.tar.gz"
      sha256 "c4e14fe8c54ec148ed07e8baf8cca36d73ec6c7083018c788da71bdb837f7a5e"
    end
    on_intel do
      url "https://github.com/EmbedHarbor/ehbom/releases/download/v0.1.0/ehbom-0.1.0-linux-amd64.tar.gz"
      sha256 "73db331c4a4134c4c0ab25629cf768cf674b7e35ba8e6bde391ee5ebb42cab77"
    end
  end

  def install
    bin.install "ehbom"
    pkgshare.install "conformance", "testdata", "licenses", "internal"
    doc.install "NOTICE", "LICENSE", "README.md", "README.zh-CN.md", "docs"
  end

  test do
    assert_match version.to_s, shell_output("#{bin}/ehbom version")
    cp_r pkgshare/"testdata", testpath
    system "sh", pkgshare/"conformance/allow.sh", bin/"ehbom"
  end
end
