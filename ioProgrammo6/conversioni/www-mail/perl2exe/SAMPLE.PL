#!/usr/bin/perl

print "This is the test.pl script\n";

print "ARGV = @ARGV\n";
print "Script = $0\n";
$sourceExe = $ENV{'sourceExe'};
print "env sourceExe = $sourceExe\n";

print "foo = $foo\n";

for ($i = 0; $i < 2; $i++) {
 print "i = $i\n";
 sleep(1);
}

