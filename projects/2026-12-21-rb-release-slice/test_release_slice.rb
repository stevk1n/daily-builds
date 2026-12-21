# frozen_string_literal: true

require 'open3'
require 'rbconfig'
require 'tmpdir'
require_relative 'release_slice'

cases = []
def verify(actual, expected)
  raise "Expected #{expected.inspect}, got #{actual.inspect}" unless actual == expected
end

def rejects(input, version, pattern)
  begin
    ReleaseSlice.extract(input, version)
  rescue ArgumentError => error
    raise error unless error.message.match?(pattern)
    return
  end
  raise 'expected rejection'
end

cases << -> {
  sample = File.read(File.join(__dir__, 'sample.md'))
  output = ReleaseSlice.extract(sample, '1.2.0')
  verify(output, "## [1.2.0] - 2026-12-21\n\n### Added\n\n- Import a course from a code.\n\n[1.2.0]: https://example.com/releases/1.2.0\n")
}
cases << -> { verify(ReleaseSlice.extract("## [Unreleased]\n\n- WIP\n", 'Unreleased'), "## [Unreleased]\n\n- WIP\n") }
cases << -> {
  section = "## [2.0]\n\n" + "\x60" * 4 + "\n## [fake]\n" + "\x60" * 3 + "\n## [still-code]\n" + "\x60" * 4 + "\n- Visible.\n"
  verify(ReleaseSlice.extract(section + "## [next]\n", '2.0'), section)
}
cases << -> {
  verify(ReleaseSlice.extract("~~~\n## [2.0]\n~~~\n## [2.0] ##\nbody\n# end\n", '2.0'), "## [2.0] ##\nbody\n")
}
cases << -> {
  input = "## [v1]\r\n[v1]: https://example.com/1\r\n## [v2]\r\n"
  verify(ReleaseSlice.extract(input, 'v1'), "## [v1]\r\n[v1]: https://example.com/1\n")
}
cases << -> { rejects("## [v1]\n## [v1]\n", 'v1', /duplicate/) }
cases << -> { rejects("## [v10]\n", 'v1', /not found/) }
cases << -> { rejects("## [v1]\n", 'v1 --extra', /invalid version/) }
cases << -> {
  program = File.join(__dir__, 'release_slice.rb')
  Dir.mktmpdir do |dir|
    path = File.join(dir, 'CHANGELOG.md')
    File.binwrite(path, "\xEF\xBB\xBF## [v1]\nhello\n")
    out, err, status = Open3.capture3(RbConfig.ruby, program, path, 'v1')
    verify([out, err, status.exitstatus], ["## [v1]\nhello\n", '', 0])
    out, err, status = Open3.capture3(RbConfig.ruby, program, path, 'v2')
    verify([out, err, status.exitstatus], ['', "version not found: v2\n", 1])
  end
}

cases << -> {
  body = "## [1.0]\n~~~\n[1.0]: https://example.com/fake\n~~~\n"
  tail = "## [0.9]\n\n[1.0]: https://example.com/real\n"
  verify(ReleaseSlice.extract(body + tail, '1.0'), body + "\n[1.0]: https://example.com/real\n")
}

cases.each(&:call)
puts "#{cases.length} tests passed"
