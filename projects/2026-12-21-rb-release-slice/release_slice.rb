# frozen_string_literal: true

module ReleaseSlice
  VERSION = /\A[0-9A-Za-z][0-9A-Za-z._+-]*\z/
  HEADING = /\A {0,3}([#]{1,6})[ \t]+(.*)\z/
  FENCE = /\A {0,3}(?:([\x60]{3,})([^\x60]*$)|(~{3,})(.*$))/
  TARGET = /\A\[([^\]]+)\](?:[ \t]+.*)?\z/
  LINK = /\A {0,3}\[([^\]\n]+)\]:[ \t]*\S/

  def self.extract(input, version)
    raise ArgumentError, 'invalid version identifier' unless version.match?(VERSION)

    sections = []
    definitions = Hash.new { |hash, key| hash[key] = [] }
    fence = nil
    active = nil
    input.each_line do |line|
      logical = line.chomp
      if fence
        active&.push(line)
        if logical.match?(/\A {0,3}#{Regexp.escape(fence[0])}{#{fence[1]},}[ \t]*\z/)
          fence = nil
        end
        next
      end
      if (opening = logical.match(FENCE))
        token = opening[1] || opening[3]
        fence = [token[0], token.length]
        active&.push(line)
        next
      end
      if (heading = logical.match(HEADING)) && heading[1].length <= 2
        active = nil
        if heading[1].length == 2
          label = heading[2].sub(/[ \t]+#+[ \t]*\z/, '').strip
          if label.match(TARGET)&.[](1) == version
            active = [line]
            sections << active
          end
        end
        next
      end
      if (link = logical.match(LINK))
        definitions[link[1].downcase] << line
      end
      active&.push(line)
    end
    raise ArgumentError, "version not found: #{version}" if sections.empty?
    raise ArgumentError, "duplicate version heading: #{version}" if sections.length != 1

    lines = sections.first
    last = lines.rindex { |line| !line.strip.empty? }
    section = lines[0..last].join.chomp
    matching = definitions[version.downcase]
    line_ids = lines.map(&:object_id)
    if !matching.empty? && (matching.map(&:object_id) & line_ids).empty?
      section += "\n\n#{matching.first.chomp}"
    end
    section + "\n"
  end
end

if $PROGRAM_NAME == __FILE__
  begin
    raise ArgumentError, 'Usage: ruby release_slice.rb CHANGELOG.md VERSION' unless ARGV.length == 2

    input = File.read(ARGV[0], encoding: 'UTF-8')
    raise ArgumentError, 'changelog is not valid UTF-8' unless input.valid_encoding?

    puts ReleaseSlice.extract(input.delete_prefix("\uFEFF"), ARGV[1])
  rescue ArgumentError, SystemCallError => e
    warn e.message
    exit 1
  end
end
