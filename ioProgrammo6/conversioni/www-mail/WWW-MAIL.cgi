

#!/usr/local/bin/perl

# WWW-Mail v2.01 <http://www.econ.cbs.dk/vejrum/www-mail.html>
# (C) 1994,1996 - Søren Vejrum <vejrum@cbs.dk>

# WWW-Mail is a World Wide Web Mail Client/Gateway
# Install WWW-Mail on your web-server to enable access to read and
# send Internet email from web-browsers.

# This program can be used freely for non-commercial use, but you
# cannot distribute modified versions of it.

# See the URL above for further information.

# Please modify the following lines according to your local system:

$defaultmailserver = 'hp4.cbs.dk';

$sourcefile = '/usr/contrib/data/www/people/ecvejrum/WWW-MAIL.201.cgi';
$url = 'http://www.econ.cbs.dk/vejrum/WWW-MAIL.201.cgi';

require '/usr/contrib/data/www/people/ecvejrum/cgi-lib.pl';
require '/usr/contrib/data/www/people/ecvejrum/base64.pl';

# You may also need to change these lines:

$sockaddr = 'S n a4 x8';
$AF_INET = 2;
$PROTOCOL = 0;
$SOCK_STREAM = 1;

# Thanks to Johan Hofvander <Johan.Hofvander@sdi.slu.se> who says that
# if you are using a Solaris box you may want to do something like this:
#
# require 'sys/socket.ph';
# if ( defined( &main'PF_INET )) {
#     $SOCK_STREAM = &main'SOCK_STREAM;
# }

#####################################################################
# You should not need to modify anything below this
#####################################################################

$SMTP_port = 25;
$POP3_port = 110;
$IMAP_port = 143;

$BODY = "<BODY TEXT=#000000 BGCOLOR=#FFFFFF LINK=#FF0000 VLINK=#800080 ALINK=#0000FF>";
$COL1 = "<TD VALIGN=bottom WIDTH=33%>";
$COL2 = "<TD VALIGN=top WIDTH=33%>";

if ($ENV{'QUERY_STRING'} eq 'source') {
    print "Content-Type: text/plain\r\n\r\n";
    open(SOURCE,$sourcefile);
    print <SOURCE>;
    close(SOURCE);
    exit(0);
}

&ReadParse();
$destaddr = $in{"destaddr"};
$destname = $in{"destname"};
$fromaddr = $in{"fromaddr"};
$fromname = $in{"fromname"};
$filter = $in{"filter"};
if ( $in{"mailserver"} ne "" ) {
    $mailserver = $in{"mailserver"};
} else {
    $mailserver = $defaultmailserver;
}
if ( $in{"order"} ne "" ) {
    $order = $in{"order"};
} else {
    $order = "Newest";
}

if ($ENV{'REQUEST_METHOD'} eq 'GET') {
    if ($ENV{'QUERY_STRING'} =~ /^$/ ) {
        print "Content-Type: text/html\r\n\r\n";
        &RegisterUser("");
    } elsif ($ENV{'QUERY_STRING'} =~ /(.+)\@(.+)\/(.*)/) {
        $encoded = $1;
        $in{"mailserver"} = $2;
        $encoded =~ s/-/\//g;
        $decoded = &base64'b64decode($encoded);
        if ($decoded =~ /^([0-9]+)\.([0-9]+)-([^:]+):([^\@]+)$/) {
            $article = $1;
            $attachment = $2;
            $in{"login"} = $3;
            $in{"password"} = $4;
            &GetAttachment();
        }
    } elsif (( $in{"mailserver"} ne "" ) && ( $in{"login"} ne "" ) && ( $in{"password"} ne "" )) {
        &ShowMailbox();
    }
} elsif ($ENV{'REQUEST_METHOD'} eq 'POST') {
    &ReadAttachment();
    ($article, $foo) = split(/\?/i, $ENV{'QUERY_STRING'});
    if (defined $in{'delete'}) {
        &DeleteMessage();
    } elsif (defined $in{"sendnew"}) {
        &SendNew();
    } elsif (defined $in{"sendforward"}) {
        &SendForward();
    } elsif (defined $in{"sendreply"}) {
        &SendReply();
    } elsif (defined $in{'new'}) {
        &NewMessage();
    } elsif (defined $in{'reply'}) {
        &ReplyMessage();
    } elsif (defined $in{'forward'}) {
        &ForwardMessage();
    } else { # if (defined $in{'read'}) {
        if (!($in{'login'} && $in{'password'})) {
            print "Content-Type: text/html\r\n\r\n";
            &Missing_input();
        } elsif ($article eq '') {
            &ShowMailbox();
        } else {
            &ShowMessage();
        }
    }
}
exit(0);

sub RegisterUser {
    $loginmessage = @_[0];
    $orderoptions = "<OPTION>Newest<OPTION>Oldest<OPTION>Sender<OPTION>Subject";
    $orderoptions =~ s/<OPTION>$order/<OPTION SELECTED>$order/;
    print <<EOH;
<HTML><HEAD><TITLE>WWW-Mail v2.01</TITLE></HEAD>
$BODY
<H1><A HREF="http://www.econ.cbs.dk/people/ecvejrum/www-mail.html">WWW-Mail v2.01</A></H1>
<H4>Copyright 1994,1996 -
<a href=\"http://www.econ.cbs.dk/people/ecvejrum/\"> S&oslash;ren Vejrum</a>
&lt;<a href=\"mailto:vejrum\@cbs.dk/\">vejrum\@cbs.dk</a>&gt;
</h4>
<hr>
<TABLE WIDTH=100% BORDER=0>
<FORM ACTION=\"$url\" METHOD=POST>
<TR><TD WIDTH=16%></TD><TD WIDTH=16%></TD><TD WIDTH=16%></TD>
<TD WIDTH=16%></TD><TD WIDTH=16%></TD><TD WIDTH=16%></TD></TR>
<TR><TD COLSPAN=6>
<INPUT TYPE="submit" NAME=new VALUE=\"New message\">
<INPUT TYPE="submit" NAME=read VALUE=\"Open mailbox\">
<B><FONT SIZE=+1>Order</FONT></B>:
<SELECT NAME=order>$orderoptions</SELECT>
<B><FONT SIZE=+1>Filter</FONT></B>:
<INPUT SIZE=20 NAME=filter VALUE=\"$filter\"><P>
</TD></TR>

<TR><TD COLSPAN=2 VALIGN=top>
<B><FONT SIZE=+1>Mail server</FONT></B>:<BR>
<INPUT VALUE="$mailserver" SIZE=20 NAME=mailserver><P>
</TD><TD COLSPAN=2 VALIGN=top>
<B><FONT SIZE=+1>Username</FONT></B>:<BR>
<INPUT VALUE="$in{'login'}" SIZE=20 NAME=login><P>
</TD><TD COLSPAN=2 VALIGN=top>
<B><FONT SIZE=+1>Password</FONT></B>:<BR>
<INPUT TYPE="password" VALUE="$in{'password'}" SIZE=20 NAME=password><P>
</TD></TR>
</FORM></TABLE>

$loginmessage

<HR>
<FONT SIZE=+1 COLOR=red><B>WARNING!</B></FONT><BR>
Exit your web-browser after using WWW-Mail or somebody else may be able to 
access your mailbox and discover your password.
<P>
Do not use any WWW-Mail running on an untrusted server as whoever installed
it may have changed it so that he/she can extract your password.
<P>
You should only use WWW-Mail through <I>http</I> to servers where you would
not hesitate to use <I>telnet</I> or <I>ftp</I>.
You should only use WWW-Mail on a remote server over an untrusted network
through secure protocols like <I>https</I> and <I>shttp</I>).
</BODY></HTML>
EOH
}

sub Missing_input {
        print <<EOH;
<HTML><HEAD><TITLE>Mailread error</TITLE></HEAD>
$BODY
<H1>Mailread error</H1>
<P>You must fill in the <B>Mail server</B>, <B>Username</B>: and <B>Password</B>: 
fields to use email.</P>
</BODY></HTML>
EOH
        exit(0);
}

sub ShowMailbox {
    $mailprotocol = &ConnectMailserver();
    print "Content-Type: text/html\r\n\r\n";
    $orderoptions = "<OPTION>Newest<OPTION>Oldest<OPTION>Sender<OPTION>Subject";
    $orderoptions =~ s/<OPTION>$order/<OPTION SELECTED>$order/;
    $account = $in{"login"}."\@".$in{"mailserver"};

    if ( $mailprotocol eq "IMAP" ) {
        &IMAPShowMailbox();
        close(remote_IMAP);
    } elsif ( $mailprotocol eq "POP3" ) {
        &POP3ShowMailbox();
        close(remote_POP3);
    } else {
        &FailedLogin();
    }
    &ShowMessageHeaders();
    print "</BODY></HTML>\n";
}

sub ShowMailboxHeader {
    print <<EOH;
<HTML><HEAD><TITLE>Mailbox: $account</TITLE></HEAD>
$BODY
<H1>Mailbox: <A HREF=\"mailto:$account\">$account</A></H1>
<FORM ACTION=\"$url\" METHOD=POST>
<INPUT TYPE=hidden VALUE=\"$in{'mailserver'}\" NAME=mailserver>
<INPUT TYPE=hidden VALUE=\"$in{'login'}\" NAME=login>
<INPUT TYPE=hidden VALUE=\"$in{'password'}\" NAME=password>
<INPUT TYPE=\"submit\" NAME=new VALUE=\"New message\">
<INPUT TYPE=\"submit\" NAME=read VALUE=\"Reopen mailbox\">
<B><FONT SIZE=+1>Order</FONT></B>:
<SELECT NAME=order>$orderoptions</SELECT>
<B><FONT SIZE=+1>Filter</FONT></B>:
<INPUT SIZE=20 NAME=filter VALUE=\"$filter\">
</FORM><BR>
EOH
}

sub ShowEntryForm {
    print <<EOH;
<TABLE WIDTH=100% BORDER=0>
<FORM ACTION="$url?$article" METHOD=POST ENCTYPE="multipart/form-data">
<INPUT TYPE=hidden VALUE=\"$in{'mailserver'}\" NAME=mailserver>
<INPUT TYPE=hidden VALUE=\"$in{'login'}\" NAME=login>
<INPUT TYPE=hidden VALUE=\"$in{'password'}\" NAME=password>
<TR><TD VALIGN=top WIDTH=50%>
<B><FONT SIZE=+1>From name</FONT></B>:<BR>
<INPUT VALUE="$fromname" SIZE=40 NAME=fromname><BR>
<B><FONT SIZE=+1>email address</FONT></B>:<BR>
<INPUT VALUE="$fromaddr" SIZE=40 NAME=fromaddr><BR></P>
</TD><TD VALIGN=top WIDTH=50%>
<B><FONT SIZE=+1>To name</FONT></B>:<BR>
<INPUT VALUE="$destname" SIZE=40 NAME=destname><BR>
<B><FONT SIZE=+1>email address</FONT></B>:<BR>
<INPUT VALUE="$destaddr" SIZE=40 NAME=destaddr><BR></P>
</TD></TR><TR><TD COLSPAN=2 VALIGN=top>
<P><B><FONT SIZE=+1>Subject</FONT></B>:
      <INPUT VALUE="$subject" SIZE=80 NAME=subject><BR></P>
</TD></TR><TR><TD COLSPAN=2 VALIGN=top>
   <TEXTAREA ROWS=20 COLS=80 NAME="body">$input</TEXTAREA></P>
</TD></TR><TR><TD COLSPAN=2 VALIGN=top>
<P><B><FONT SIZE=+1>Attachment</FONT></B>:
      <INPUT TYPE=file SIZE=60 NAME=attachment><BR></P>
<P><INPUT TYPE="submit" NAME="$submitname" VALUE="$submitvalue">
</TD></TR>
</FORM>
</TABLE>
EOH
}

sub DeleteMessage {
    $mailprotocol = &ConnectMailserver();
    if ( $mailprotocol eq "IMAP" ) {
        &IMAPDeleteMessage();
        close(remote_IMAP);
    } elsif ( $mailprotocol eq "POP3" ) {
        &POP3DeleteMessage();
        close(remote_POP3);
    } else {
        &FailedLogin();
    }
    &ShowMailbox();
}

sub IMAPShowMailbox {
    select(remote_IMAP); $| = 1; select(STDOUT); $| = 1;

    $_ = <remote_IMAP>;
    $n = $n + 1;
    print remote_IMAP "Q$n LOGIN $in{'login'} $in{'password'}\r\n";
    $login = &IMAPGetReply("Q$n");

    if ( $login !~ /OK/ ) {
        &FailedLogin();
    } else {
        &ShowMailboxHeader();

        $n = $n + 1;
        print remote_IMAP "Q$n SELECT INBOX\r\n";
        $articles = &IMAPGetSelectReply("Q$n");

        $n = $n + 1;
        print remote_IMAP "Q$n EXPUNGE\r\n";
        $articles = &IMAPGetSelectReply("Q$n");

        if ($articles != 0) {
            $n = $n + 1;
            print remote_IMAP "Q$n FETCH 1:$articles (FLAGS RFC822.HEADER)\r\n";
            &IMAPGetFetchHeadersReply("Q$n");
        } else {
            &NoMail;
        }
    }

    $n = $n + 1;
    print remote_IMAP "Q$n LOGOUT\r\n";
    &IMAPGetReply("Q$n");
}

sub POP3ShowMailbox {
    local($article);
    select(remote_POP3); $| = 1; select(STDOUT); $| = 1;

    $_ = <remote_POP3>;
    print remote_POP3 "USER $in{'login'}\r\n";
    if (&POP3GetReply) {
        print remote_POP3 "PASS $in{'password'}\r\n";
        if (&POP3GetReply) {
            &ShowMailboxHeader();
            print remote_POP3 "LIST\r\n";
            $articles = &POP3GetListReply;
            if ($articles != 0) {
                print "<TABLE WIDTH=\"100%\">\n";
                $fetched = "Seen";
                $article = 0;
                while ($article != $articles) {
                    $article = $article + 1;
                    print remote_POP3 "TOP $article 0\r\n";
                    &POP3GetFetchHeadersReply;
                }
            } else {
                &NoMail;
            }
        } else {
            &FailedLogin;
        }
    } else {
        &FailedLogin;
    }
    print remote_POP3 "QUIT\r\n";
    &POP3GetReply;
}

sub NoMail {
    print "There is no mail in the mailbox.<P>\n";
}

sub FailedLogin {
    &RegisterUser( "<CENTER><B>Your login information is incorrect or your mailbox is unavailable.<BR>Please validate the Mail server, Username and Password values.</B><P></CENTER>" );
}

sub GetMessage {
    $mailprotocol = &ConnectMailserver();
    if ( $mailprotocol eq "IMAP" ) {
        &IMAPGetMessage;
        close( remote_IMAP );
        return 1;
    } elsif ( $mailprotocol eq "POP3" ) {
        &POP3GetMessage;
        close( remote_POP3 );
        return 1;
    } else {
        &FailedLogin();
    }
    return 0;
}

sub IMAPGetMessage {
    select(remote_IMAP); $| = 1; select(STDOUT); $| = 1;

    $_ = <remote_IMAP>;

    $n = $n + 1;
    print remote_IMAP "Q$n LOGIN $in{'login'} $in{'password'}\r\n";
    &IMAPGetReply("Q$n");

    $n = $n + 1;
    print remote_IMAP "Q$n SELECT INBOX\r\n";
    $articles = &IMAPGetSelectReply("Q$n");

    if ($articles >= $article) {
        $n = $n + 1;
        print remote_IMAP "Q$n FETCH $article RFC822.HEADER\r\n";
        &IMAPGetFetchHeaderReply("Q$n");

        $n = $n + 1;
        print remote_IMAP "Q$n FETCH $article RFC822.TEXT\r\n";
        &IMAPGetFetchTextReply("Q$n");

        $n = $n + 1;
        print remote_IMAP "Q$n STORE $article +FLAGS \(\\Seen\)\r\n";
        &IMAPGetReply("Q$n");
    }

    $n = $n + 1;
    print remote_IMAP "Q$n LOGOUT\r\n";
    &IMAPGetReply("Q$n");
}

sub POP3GetMessage {
    select(remote_POP3); $| = 1; select(STDOUT); $| = 1;
    $_ = <remote_POP3>;
    print remote_POP3 "USER $in{'login'}\r\n";
    &POP3GetReply;
    print remote_POP3 "PASS $in{'password'}\r\n";
    &POP3GetReply;
    print remote_POP3 "LIST\r\n";
    $articles = &POP3GetListReply;

    if ($articles >= $article) {
        print remote_POP3 "RETR $article\r\n";
        &POP3GetFetchHeaderReply;
        &POP3GetFetchTextReply;
    }

    print remote_POP3 "QUIT\r\n";
    &POP3GetReply;
}

sub IMAPDeleteMessage {
    select(remote_IMAP); $| = 1; select(STDOUT); $| = 1;

    $_ = <remote_IMAP>;

    $n = $n + 1;
    print remote_IMAP "Q$n LOGIN $in{'login'} $in{'password'}\r\n";
    &IMAPGetReply("Q$n");

    $n = $n + 1;
    print remote_IMAP "Q$n SELECT INBOX\r\n";
    $articles = &IMAPGetSelectReply("Q$n");

    if ($articles >= $article) {
        $n = $n + 1;
        print remote_IMAP "Q$n STORE $article \+FLAGS \(\\DELETED\)\r\n";
    }

    $n = $n + 1;
    print remote_IMAP "Q$n LOGOUT\r\n";
    &IMAPGetReply("Q$n");
}

sub POP3DeleteMessage {
    select(remote_POP3); $| = 1; select(STDOUT); $| = 1;
    $_ = <remote_POP3>;
    print remote_POP3 "USER $in{'login'}\r\n";
    &POP3GetReply;
    print remote_POP3 "PASS $in{'password'}\r\n";
    &POP3GetReply;
    print remote_POP3 "LIST\r\n";
    $articles = &POP3GetListReply;

    if ($articles >= $article) {
        print remote_POP3 "DELE $article\r\n";
    }
    print remote_POP3 "QUIT\r\n";
    &POP3GetReply;
}

sub IMAPGetFetchHeadersReply {
    $tag = $_[0];
    local($article,$from,$subject,$date,$returnto,$fetched);
    $article = 0;
    do {
        $_ = <remote_IMAP>;
        if ($_ =~ /^\* +.+ +FETCH/) {
            if ($article != 0) {
                print "<TABLE WIDTH=\"100%\">\n";
                &IndexMessageHeader();
                print "</TABLE>\n";
            }
            $fetched = $_;
            ($article) = /^\* +(\d+) +FETCH/;
        } elsif ($_ =~ /^From: (.+)$/) {
            ($from) = /^From: (.+)$/;
            ($from) =~ s/</&lt;/;
            ($from) =~ s/>/&gt;/;
            ($from) =~ s/\r//;
            ($from) =~ s/\n//;
            if ( $from =~ /(.*)=\?iso-[0-9]+-1\?Q\?(.+)\?=(.*)/i ) {
                $savecontent = $content;
                $savecontenttransferencoding = $contenttransferencoding;
                $content = $1.$2.$3;
                $contenttransferencoding = "Quoted-Printable";
                &DecodeContent();
                $from = $content;
                $content = $savecontent;
                $contenttransferencoding = $savecontenttransferencoding;
            }
            $_ = $from;
            ($returnto) = /&lt;(.+)&gt;/;
            if ($returnto eq '') { $returnto = $from; }
        } elsif ($_ =~ /^Subject: (.+)$/) {
            ($subject) = /^Subject: (.+)$/;
            $subject =~ s/</&lt;/g;
            $subject =~ s/>/&gt;/g;
            $subject =~ s/\r//;
            $subject =~ s/\n//;
            if ( $subject =~ /(.*)=\?iso-[0-9]+-1\?Q\?(.+)\?=(.*)/i ) {
                $savecontent = $content;
                $savecontenttransferencoding = $contenttransferencoding;
                $content = $1.$2.$3;
                $contenttransferencoding = "Quoted-Printable";
                &DecodeContent();
                $subject = $content;
                $content = $savecontent;
                $contenttransferencoding = $savecontenttransferencoding;
            }
        } elsif ($_ =~ /^Date: (.+[0-9]{1,2}:[0-9]{2}:[0-9]{2}).*$/ ) {
            ($date) = /^Date: (.+[0-9]{1,2}:[0-9]{2}:[0-9]{2}).*$/;
        } elsif ($_ =~ /^Mime-Version: (.+)$/i) {
            $mimeversion = $1;
        } elsif ($_ =~ /^Content-Type: (.+)$/i) {
            $contenttype = $1;
        }
    } until ($_ =~ /^$tag/);
    print "<TABLE WIDTH=\"100%\">\n";
    &IndexMessageHeader();
    print "</TABLE>\n";
}

sub POP3GetFetchHeadersReply {
    local($from,$subject,$date,$returnto);
    print "<TABLE WIDTH=\"100%\">\n";
    $_ = <remote_POP3>;
    while ($_ !~ /^\.\r\n/) {
        if ($_ =~ /^From: (.+)$/) {
            ($from) = /^From: (.+)$/;
            ($from) =~ s/</&lt;/;
            ($from) =~ s/>/&gt;/;
            ($from) =~ s/\r//;
            ($from) =~ s/\n//;
            if ( $from =~ /(.*)=\?iso-[0-9]+-1\?Q\?(.+)\?=(.*)/i ) {
                $savecontent = $content;
                $savecontenttransferencoding = $contenttransferencoding;
                $content = $1.$2.$3;
                $contenttransferencoding = "Quoted-Printable";
                &DecodeContent();
                $from = $content;
                $content = $savecontent;
                $contenttransferencoding = $savecontenttransferencoding;
            }
            $_ = $from;
            ($returnto) = /&lt;(.+)&gt;/;
            if ($returnto eq '') { $returnto = $from; }
        } elsif ($_ =~ /^Subject: (.+)$/) {
            ($subject) = /^Subject: (.+)$/;
            $subject =~ s/</&lt;/g;
            $subject =~ s/>/&gt;/g;
            ($subject) =~ s/\r//;
            ($subject) =~ s/\n//;
            if ( $subject =~ /(.*)=\?iso-[0-9]+-1\?Q\?(.+)\?=(.*)/i ) {
                $savecontent = $content;
                $savecontenttransferencoding = $contenttransferencoding;
                $content = $1.$2.$3;
                $contenttransferencoding = "Quoted-Printable";
                &DecodeContent();
                $subject = $content;
                $content = $savecontent;
                $contenttransferencoding = $savecontenttransferencoding;
            }
        } elsif ($_ =~ /^Date: (.+[0-9]{1,2}:[0-9]{2}:[0-9]{2}).*$/ ) {
            ($date) = /^Date: (.+[0-9]{1,2}:[0-9]{2}:[0-9]{2}).*$/;
        } elsif ($_ =~ /^Mime-Version: (.+)$/i) {
            $mimeversion = $1;
        } elsif ($_ =~ /^Content-Type: (.+)$/i) {
            $contenttype = $1;
        }
        $_ = <remote_POP3>;
    }
    &IndexMessageHeader();
    print "</TABLE>\n";
}

sub IMAPGetFetchHeaderReply {
    $tag = $_[0];
    do {
        $_ = <remote_IMAP>;
        if ($_ =~ /^From: (.+)$/) {
            $from = $1;
            $from =~ s/</&lt;/;
            $from =~ s/>/&gt;/;
            $from =~ s/\r//;
            $from =~ s/\n//;
        } elsif ($_ =~ /^Subject: (.+)$/) {
            $subject = $1;
            $subject =~ s/</&lt;/g;
            $subject =~ s/>/&gt;/g;
            $subject =~ s/\r//;
            $subject =~ s/\n//;
        } elsif ($_ =~ /^Date: (.+)$/ ) {
            $date = $1;
            ($date) = /^Date: (.+)$/;
        } elsif ($_ =~ /^Mime-Version: (.+)$/i) {
            $mimeversion = $1;
        } elsif ($_ =~ /^Content-Type: (.+)$/i) {
            $contenttype = $1;
        } elsif ($_ =~ /^Content-Transfer-Encoding: (.+)$/i) {
            $contenttransferencoding = $1;
        }
    } until ($_ =~ /^$tag/);
    $_ = $from;
    ($returnto) = /.*&lt;(.+)&gt;.*/;
    if ($returnto eq '') { $returnto = $from; }
}

sub POP3GetFetchHeaderReply {
    do {
        $_ = <remote_POP3>;
        if ($_ =~ /^From: (.+)$/) {
            ($from) = /^From: (.+)$/;
            $from =~ s/</&lt;/;
            $from =~ s/>/&gt;/;
            $from =~ s/\r//;
            $from =~ s/\n//;
        } elsif ($_ =~ /^Subject: (.+)$/) {
            ($subject) = /^Subject: (.+)$/;
            $subject =~ s/</&lt;/g;
            $subject =~ s/>/&gt;/g;
            $subject =~ s/\r//;
            $subject =~ s/\n//;
        } elsif ($_ =~ /^Date: (.+)$/ ) {
            ($date) = /^Date: (.+)$/;
        } elsif ($_ =~ /^Mime-Version: (.+)$/i) {
            $mimeversion = $1;
        } elsif ($_ =~ /^Content-Type: (.+)$/i) {
            $contenttype = $1;
        } elsif ($_ =~ /^Content-Transfer-Encoding: (.+)$/i) {
            $contenttransferencoding = $1;
        }
    } until ($_ =~ /^\r\n/);
    $_ = $from;
    ($returnto) = /.*&lt;(.+)&gt;.*/;
    if ($returnto eq '') { $returnto = $from; }
}

sub IMAPGetFetchTextReply {
    $tag = $_[0];
    do {
        $_ = <remote_IMAP>;
        if ($_ =~ /^\* .*FETCH/) {
        } elsif ($_ =~ /^\)\r\n/) {
        } elsif ($_ =~ /^ FLAGS.*\\Seen/) {
        } elsif ($_ =~ /^$tag/) {
        } elsif ($_ =~ /^\.\r\n/) {
        } elsif ($_ =~ /^\.\n/) {
        } else {
            $body = $body.$_;
        }
    } until ($_ =~ /^$tag/);
}

sub POP3GetFetchTextReply {
    do {
        $_ = <remote_POP3>;
        if ($_ =~ /^\.\r\n/) {
        } elsif ($_ =~ /^\.\n/) {
        } else {
            $body = $body.$_;
        }
    } until ($_ =~ /^\.\r\n/);
}

sub IMAPGetSelectReply {
    $tag = $_[0];
    local($articles);
    do {
        $_ = <remote_IMAP>;
        if ($_ =~ /^\* +.+ +EXISTS/) {
            ($articles) = /^\* +(\d+) +EXISTS/;
        }
    } until ($_ =~ /^$tag/);
    return $articles;
}

sub POP3GetListReply {
    local($articles);
    $articles = 0;
    $_ = <remote_POP3>;
    while (<remote_POP3> !~ /^\.\r\n/) {
        $articles = $articles + 1;
    }
    return $articles;
}

sub IMAPGetReply {
    $tag = $_[0];
    do {
        $_ = <remote_IMAP>;
    } until ($_ =~ /^$tag/);
    return $_;
}

sub POP3GetReply {
    $_ = <remote_POP3>;
    if ($_ =~ /^\+OK/) {
        return 1;
    } else {
        return 0;
    }
}

sub SMTPGetReply {
    $tag = $_[0];
    $_ = <remote_SMTP>;
    if ($_ =~ /$tag.*/) {
        return 1;
    } else {
        return 0;
    }
}

sub IndexMessageHeader {
    if ( $filter ne "" ) {
        if (( $subject !~ /$filter/i ) && ( $from !~ /$filter/i ) && ( $date !~ /$filter/i )) {
            return 0;
        }
    }

    $messageheader = "<TR>$COL1
$date
</TD><TD>
<A HREF=\"mailto:$returnto\">$from</A>
</TD></TR>
<TR>$COL2
<FORM ACTION=\"$url\?$article\" METHOD=POST>
<INPUT TYPE=\"submit\" NAME=read VALUE=\"Read\">
<INPUT TYPE=\"submit\" NAME=reply VALUE=\"Reply\">
<INPUT TYPE=\"submit\" NAME=delete VALUE=\"Delete\">
<INPUT TYPE=hidden VALUE=\"$fromname\" NAME=fromname>
<INPUT TYPE=hidden VALUE=\"$fromaddr\" NAME=fromaddr>
<INPUT TYPE=hidden VALUE=\"$in{'mailserver'}\" NAME=mailserver>
<INPUT TYPE=hidden VALUE=\"$in{'login'}\" NAME=login>
<INPUT TYPE=hidden VALUE=\"$in{'password'}\" NAME=password>
</TD><TD VALIGN=top>";
    if ($fetched =~ /Recent/) {
        $messageheader .= "<font size=-1>[<b>NEW</b>]</font> ";
    } elsif ($fetched !~ /Seen/) {
        $messageheader .= "<font size=-1>[<b>UNREAD</b>]</font> ";
    }
    if ($fetched =~ /Answered/) {
        $messageheader .= "<font size=-1>[<b>ANSWERED</b>]</font> ";
    }
    $messageheader .= "<font size=+1><b>$subject</b></font><P></FORM></TD></TR>\n";
    $date =~ /..., (.?.) (...) (.{1,4}) (.?.):(..):(..)/;
    $day = $1; $month = $2; $year = $3; $hour = $4; $minute = $5; $second = $6;
    if ( $year < 100 ) { $year += 1900; }
    $number = 1;
    foreach $tmp ( "Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec" ) {
        if ( $month =~ /$tmp/i ) { $month = $number; }
        $number += 1;
    }
    $subject =~ tr/a-z/A-Z/;
    $from =~ tr/a-z/A-Z/;
    if ( $order =~ /Subject/i ) {
        $mailboxindex = $subject.$from.$year.$month.$day.$hour.$minute.$second;
    } elsif ( $order =~ /Sender/i ) {
        $mailboxindex = $from.$year.$month.$day.$hour.$minute.$second.$subject;
    } elsif ( $order =~ /Newest/i ) {
        $year = 10000 - $year;
        $month = 100 - $month;
        $day = 100 - $day;
        $hour = 100 - $hour;
        $minute = 100 - $minute;
        $second = 100 - $second;
        $mailboxindex = $year.$month.$day.$hour.$minute.$second.$from.$subject;
    } elsif ( $order =~ /Oldest/i ) {
        $year += 1000;
        $month += 10;
        $day += 10;
        $hour += 10;
        $minute += 10;
        $second += 10;
        $mailboxindex = $year.$month.$day.$hour.$minute.$second.$from.$subject;
    }
    $mailbox{$mailboxindex} = $messageheader;
}

sub ShowMessageHeaders {
    print "<TABLE WIDTH=\"100%\">\n";
    foreach $mailboxindex ( sort keys %mailbox ) {
        print $mailbox{$mailboxindex};
    }
    print "</TABLE>\n";
}

sub EncodeContent {
    if ( $contenttransferencoding =~ /Base64/i ) {
        $content = &base64'b64encode( $content );
    }
}

sub DecodeContent {
    if ( $contenttransferencoding =~ /Base64/i ) {
        $content = &base64'b64decode( $content );
    } elsif ( $contenttransferencoding =~ /Quoted-Printable/i ) {
        &DecodeQuotedPrintableContent();
    }
}

sub DecodeQuotedPrintableContent {
    $content =~ s/=20/ /g;
    $content =~ s/=09/\t/g;
    $content =~ s/=E6/&aelig;/g;
    $content =~ s/=C6/&AElig;/g;
    $content =~ s/=F8/&oslash;/g;
    $content =~ s/=D8/&Oslash;/g;
    $content =~ s/=E5/&aring;/g;
    $content =~ s/=C5/&Aring;/g;
    $content =~ s/=\r\n//g;
    $content =~ s/=\r//g;
    $content =~ s/=\n//g;
    $content =~ s/=3D/=/g;
}

sub GetAttachment {
    if ( &GetMessage() ) {
        &ReturnAttachment();
    } else {
    }
}

sub ReturnAttachment {
    &SplitContent();
    $part = $parts[$attachment];
    ($headers,$content) = split (/\r\n\r\n/,$part,2);
    $contenttype = "";
    if ( $headers =~ /\r\nContent-Type: ([^;\r\n]*)/i ) {
        $contenttype = $1;
    }
    $contenttransferencoding = "";
    if ( $headers =~ /\r\nContent-Transfer-Encoding: ([^\r\n]*)/i ) {
        $contenttransferencoding = $1;
    }
    &DecodeContent();
    print "Content-Type: $contenttype\r\n\r\n$content";
}

sub ConnectMailserver {
    $n = 0;
    if ((($name, $aliases, $type, $len, $remote_addr) = gethostbyname($in{'mailserver'}))) {
        if (socket(remote_IMAP, $AF_INET, $SOCK_STREAM, $PROTOCOL)) {
            $remote_sin = pack($sockaddr, $AF_INET, $IMAP_port, $remote_addr);
            if (connect(remote_IMAP, $remote_sin)) {
                return "IMAP";
            }
        }
        close(remote_IMAP);
        if (socket(remote_POP3, $AF_INET, $SOCK_STREAM, $PROTOCOL)) {
            $remote_sin = pack($sockaddr, $AF_INET, $POP3_port, $remote_addr);
            if (connect(remote_POP3, $remote_sin)) {
                return "POP3";
            }
        }
        close(remote_POP3);
    }
    return "";
}

sub ConnectSMTPserver {
    if ((($name, $aliases, $type, $len, $remote_addr) = gethostbyname($in{'mailserver'}))) {
        if (socket(remote_SMTP, $AF_INET, $SOCK_STREAM, $PROTOCOL)) {
            $remote_sin = pack($sockaddr, $AF_INET, $SMTP_port, $remote_addr);
            if (connect(remote_SMTP, $remote_sin)) {
                return "SMTP";
            }
        }
    }
    return "";
}

sub SplitContent {
    $prepart = "";
    $postpart = "";
    $mainpart = $body;
    if ( $mimeversion ne "" ) {
        if ( $contenttype =~ /(.*)boundary=([^;\r\n]*)(.*)/i ) {
            $boundary = $2;
            if ( $boundary =~ /"(.*)"/ ) {
                $boundary = $1;
            }
            ($prepart,$mainpart) = split (/--$boundary/,$mainpart,2);
            ($mainpart,$postpart) = split (/--$boundary--/,$mainpart,2);
            @parts = split (/--$boundary/,$mainpart);
            return 1;
        } else {
            return 0;
        }
    } else {
        return 0;
    }
}

sub SplitPart {
    ($headers,$content) = split (/\r\n\r\n/,$part,2);
    $contenttype = "";
    if ( $headers =~ /\r\nContent-Type: ([^\r\n]*)/i ) {
        $contenttype = $1;
    }
    $contenttransferencoding = "";
    if ( $headers =~ /\r\nContent-Transfer-Encoding: ([^\r\n]*)/i ) {
        $contenttransferencoding = $1;
    }
    $contentname = "";
    if ( $contenttype =~ /name=([^;\r\n]*)/i ) {
        $contentname = $1;
        if ( $contentname =~ /"(.*)"/ ) {
            $contentname = $1;
        }
    }
    if ( $contenttype =~ /([^;\r\n]+)/i ) {
        $contenttype = $1;
    }
}

sub NewMessage {
    print "Content-Type: text/html\r\n\r\n";
    $input = "";
    $destaddr = "";
    $subject = "";
    $subject = "New message";
    $submitvalue = "Send";
    $submitname = "sendnew";
    &ShowHeader();
    &ShowEntryForm();
    &ShowFooter();
}

sub ShowTextPlain {
    &DecodeContent();
    $content =~ s/</&lt;/g;
    $content=~ s/>/&gt;/g;
    $content =~ s/"/&quot;/g;
    print "<PRE>\n".$content."</PRE>\n";
}

sub ShowTextHTML {
    &DecodeContent();
    if ( $content =~ /<HTML>([.\r\n]*)<\/HTML>/i ) {
        $content = $1;
    }
    if ( $content =~ /<BODY[^>]*>([.\r\n]*)<\/BODY>/i ) {
        $content = $1;
    }
    print "\n".$content."\n";
}

sub ShowImageInline {
    $encoded = &base64'b64encode("$article.$mimepart-".$in{"login"}.":".$in{"password"});
    $encoded =~ s/\//-/g;
    $encoded =~ s/\r//g;
    $encoded =~ s/\n//g;
    print "<IMG SRC=\"$url?".$encoded."\@".$in{"mailserver"}."/".$contentname."\" ALT=\"$contentname\"><P>\n";
}

sub ShowFileAttachment {
    $encoded = &base64'b64encode("$article.$mimepart-".$in{"login"}.":".$in{"password"});
    $encoded =~ s/\//-/g;
    $encoded =~ s/\r//g;
    $encoded =~ s/\n//g;
    print "<HR><B><FONT SIZE=+1>Attachment:</FONT></B> <A HREF=\"$url?".$encoded."\@".$in{"mailserver"}."/".$contentname."\">$contentname [$contenttype]<\/A><BR><HR>\n";
}

sub ShowMessage {
    if ( &GetMessage() ) {
        print "Content-Type: text/html\r\n\r\n";
        &ShowHeader();
        &ShowActions();
        &ShowMessageContent();
        &ShowFooter();
    } else {
    }
}

sub ReplyMessage {
    if ( &GetMessage() ) {
        print "Content-Type: text/html\r\n\r\n";
        $destname = $from;
        $destaddr = $returnto;
        $subject = "Re: ".$subject;
        $submitvalue = "Reply";
        $submitname = "sendreply";
        &ShowHeader();
        $input = "";
        if ( &SplitContent() ) {
            $part = $parts[0];
            &SplitPart();
            if ( $contenttype =~ /text\/plain/i ) {
                &DecodeContent();
                $content =~ s/</&lt;/g;
                $content=~ s/>/&gt;/g;
                $content =~ s/"/&quot;/g;
                $input = $content;
                $input =~ s/\n/\n&gt; /g;
                $input = "\n\n&gt; ".$input."\n";
                &ShowEntryForm();
                $mimepart = 0;
                foreach $part (@parts) {
                    if ( $mimepart ne 0 ) {
                        &SplitPart();
                        if ( $contenttype =~ /text\/plain/i ) {
                            &ShowTextPlain();
                        } elsif ( $contenttype =~ /text\/html/i ) {
                            &ShowTextHTML();
                        } elsif (( $contenttype =~ /image\/gif/i ) || ( $contenttype =~ /image\/jpeg/i )) {
                            &ShowImageInline();
                        } else {
                            &ShowFileAttachment();
                        }
                    }
                    $mimepart = $mimepart + 1;
                }
            } else {
                $input = "\n\n&gt; ".$input."\n";
                &ShowEntryForm();
                &ShowMessageContent();
            }
        } else {
            $content = $body;
            $contenttype = "text/plain";
            $contenttransferencoding = "Quoted-Printable";
            &DecodeContent();
            $content =~ s/</&lt;/g;
            $content=~ s/>/&gt;/g;
            $content =~ s/"/&quot;/g;
            $input = $content;
            $input =~ s/\n/\n&gt; /g;
            $input = "\n\n&gt; ".$input."\n";
            &ShowEntryForm();
        }
        &ShowFooter();
    } else {
    }
}

sub ForwardMessage {
    if ( &GetMessage() ) {
        print "Content-Type: text/html\r\n\r\n";
        $input = "";
        $destaddr = "";
        $subject = "Forward: $subject";
        $submitvalue = "Forward";
        $submitname = "sendforward";
        &ShowHeader();
        &ShowEntryForm();
        &ShowMessageContent();
        &ShowFooter();
    } else {
    }
}

sub ShowHeader {
    print <<EOH;
<HTML><HEAD><TITLE>$subject</TITLE></HEAD>
$BODY
<B>
<FONT SIZE=+1>$date</FONT><BR>
<FONT SIZE=+2><A HREF=\"mailto:$returnto\">$from</A></FONT><BR>
<FONT SIZE=+3>$subject</FONT><BR>
</B>
EOH
}

sub ShowActions {
    print <<EOH;
<FORM ACTION=\"$url\?$article\" METHOD=POST>
<INPUT TYPE=hidden VALUE=\"$fromname\" NAME=fromname>
<INPUT TYPE=hidden VALUE=\"$fromaddr\" NAME=fromaddr>
<INPUT TYPE=hidden VALUE=\"$in{'mailserver'}\" NAME=mailserver>
<INPUT TYPE=hidden VALUE=\"$in{'login'}\" NAME=login>
<INPUT TYPE=hidden VALUE=\"$in{'password'}\" NAME=password>
<INPUT TYPE=\"submit\" NAME=new VALUE=\"New message\">
<INPUT TYPE=\"submit\" NAME=reply VALUE=\"Reply\">
<INPUT TYPE=\"submit\" NAME=forward VALUE=\"Forward\">
<INPUT TYPE=\"submit\" NAME=delete VALUE=\"Delete\">
</FORM><BR>
EOH
}

sub ShowFooter {
    print "</BODY></HTML>\n";
}

sub ShowMessageContent {
    if ( &SplitContent() ) {
        $mimepart = 0;
        foreach $part (@parts) {
            &SplitPart();
            if ( $contenttype =~ /text\/plain/i ) {
                &ShowTextPlain();
            } elsif ( $contenttype =~ /text\/html/i ) {
                &ShowTextHTML();
            } elsif (( $contenttype =~ /image\/gif/i ) || ( $contenttype =~ /image\/jpeg/i )) {
                &ShowImageInline();
            } else {
                &ShowFileAttachment();
            }
            $mimepart = $mimepart + 1;
        }
    } else {
        $content = $body;
        $contenttype = "text/plain";
        $contenttransferencoding = "Quoted-Printable";
        &ShowTextPlain();
    }
}

sub SendNew {
    if ( $attachment eq "" ) {
        $headers = "";
        $body     = $in{'body'};
    } else {
        $boundary = "-----$$-----WWW-Mail-2.01-----";
        $headers = "Mime-Version: 1.0\r\n";
        $headers .= "Content-Type: multipart/mixed; boundary=\"$boundary\"\r\n";
        $prepart = "This message is in MIME format.\r\n\r\n";
        $body = $prepart."--$boundary\r\n";
        $contenttype = "text/plain";
        $contenttransferencoding = "8bit";
        $content = $in{"body"};
        $body .= "Content-Type: $contenttype\r\n";
        $body .= "Content-Transfer-Encoding: $contenttransferencoding\r\n";
        $body .= "\r\n".$content."\r\n";
        $body .= "--$boundary\r\n".$attachment."\r\n";
        $body .= "--$boundary--\r\n";
    }
    &SendMessage();
}

sub SendForward {
    if ( &GetMessage() ) {
        $messagecontenttype = $contenttype;
        $messagecontenttransferencoding = $contenttransferencoding;
        if ( &SplitContent() ) {
            $headers = "Mime-Version: 1.0\r\nContent-Type: multipart/mixed; boundary=\"$boundary\"\r\n";
            $contenttype = "text/plain";
            $contenttransferencoding = "8bit";
            $content = $in{"body"};
            $body = $prepart."--$boundary\r\n";
            $body .= "Content-Type: $contenttype\r\n";
            $body .= "Content-Transfer-Encoding: $contenttransferencoding\r\n";
            $body .= "\r\n".$content."\r\n";
            if ( $attachment ne "" ) {
                $body = $body."--$boundary\r\n".$attachment;
            }
            foreach $part (@parts) {
                $body = $body."--$boundary".$part;
            }
            $body = $body."--$boundary--".$postpart;
        } else {
            if ( $attachment eq "" ) {
                $headers = "";
                $body = $in{'body'}."\r\n".$body;
            } else {
                $contenttype = "text/plain";
                $contenttransferencoding = "Quoted-Printable";
                $content = $body;
                &DecodeContent();
                $body = $content;
                $boundary = "-----$$-----WWW-Mail-2.01-----";
                $headers = "Mime-Version: 1.0\r\n";
                $headers .= "Content-Type: multipart/mixed; boundary=\"$boundary\"\r\n";
                $prepart = "This message is in MIME format.\r\n\r\n";
                $contenttype = "text/plain";
                $contenttransferencoding = "8bit";
                $content = $in{"body"}."\r\n".$body;
                $body = $prepart."--$boundary\r\n";
                $body .= "Content-Type: $contenttype\r\n";
                $body .= "Content-Transfer-Encoding: $contenttransferencoding\r\n";
                $body .= "\r\n".$content."\r\n";
                $body .= "--$boundary\r\n".$attachment."\r\n";
                $body .= "--$boundary--\r\n";
            }
        }
        &SendMessage();
    }
}

sub SendReply {
    if ( &GetMessage() ) {
        $messagecontenttype = $contenttype;
        $messagecontenttransferencoding = $contenttransferencoding;
        if ( &SplitContent() ) {
            $headers = "Mime-Version: 1.0\nContent-Type: multipart/mixed; boundary=\"$boundary\"\n";
            $body = $prepart;
            $mimepart = 0;
            foreach $part (@parts) {
                if ( $mimepart eq 0 ) {
                    $body = $body."--$boundary\n".$in{"body"}."\n";
                    if ( $attachment ne "" ) {
                        $body = $body."--$boundary".$attachment;
                    }
                } else {
                    $body = $body."--$boundary".$part;
                }
                $mimepart = $mimepart + 1;
            }
            $body = $body."--$boundary--".$postpart;
        } else {
            $boundary = "-----$$-----WWW-Mail-2.01-----";
            $headers = "Mime-Version: 1.0\r\n";
            $headers .= "Content-Type: multipart/mixed; boundary=\"$boundary\"\r\n";
            $prepart = "This message is in MIME format.\r\n\r\n";
            $contenttype = "text/plain";
            $contenttransferencoding = "8bit";
            $content = $in{"body"}."\r\n";
            $body = $prepart."--$boundary\r\n";
            $body .= "Content-Type: $contenttype\r\n";
            $body .= "Content-Transfer-Encoding: $contenttransferencoding\r\n";
            $body .= "\r\n".$content."\r\n";
            $body .= "--$boundary\r\n".$attachment."\r\n";
            $body .= "--$boundary--\r\n";
        }
        &SendMessage();
    }
}

sub SendMessage {
    $replyto  = $fromaddr;
    $sender   = $fromaddr;
    $errorsto = $fromaddr;
    $subject  = $in{'subject'};
    $realfrom = $ENV{'REMOTE_HOST'} ? $ENV{'REMOTE_HOST'} : $ENV{'REMOTE_ADDR'};
    $body =~ s/\r\n\.\r\n//g;
    $body =~ s/\n\.\n//g;

    if (($destaddr =~ /^$/) || ($fromaddr =~ /^$/) || ($subject =~ /^$/) || ($body =~ /^$/)) {
        print "Content-Type: text/html\r\n\r\n";
        print <<EOH;
<HTML><HEAD><TITLE>Error</TITLE></HEAD>
$BODY
<H1>Error</H1>
<P>You must fill in the <B>From email address</B>:, <B>To email address</B>: <B>Subject</B>: and <B>Body</B>:
fields to send mail.</P>
</BODY></HTML>
EOH
        return 0;
    }

    if ( &ConnectSMTPserver() ) {
        select(remote_SMTP); $| = 1; select(STDOUT); $| = 1;
        &SMTPGetReply("220");
        print remote_SMTP "MAIL FROM: $fromname \<$fromaddr\>\r\n";
        &SMTPGetReply("250");
        print remote_SMTP "RCPT TO: $destname <$destaddr>\r\n";
        &SMTPGetReply("250");
        print remote_SMTP "DATA\r\n";
        &SMTPGetReply("354");
        print remote_SMTP <<EOM;
From: $fromname <$fromaddr>
To: $destname <$destaddr>
Reply-To: $fromname <$replyto>
Errors-To: $fromname <$errorsto>
Sender: $fromname <$sender>
Subject: $subject
X-Mail-Gateway: WWW-Mail 2.01
X-Real-Host-From: $realfrom
$headers
$body
.
EOM
        &SMTPGetReply("250");
        print remote_SMTP "QUIT\r\n";
        &SMTPGetReply("221");
        close(remote_SMTP);
    }
    &ShowMailbox();
}

sub ReadAttachment {
    if ( $in{"attachment"} ne "" ) {
        $contentname = "attachment";
        $contenttype = "application/octet-stream";
        $contenttransferencoding = "Base64";
        $content = $in{"attachment"};
        foreach $tmp ( @in ) {
            if ( $tmp =~ /Content-Disposition: form-data; name=\"attachment\"; filename=\"([^\"]*)\"/i ) {
                $contentname = $1;
            }
            if ( $tmp =~ /Content-Type: ([^\r\n]*)/i ) {
                $contenttype = $1;
            }
        }
        &EncodeContent();
        $attachment = "Content-Type: $contenttype; name=\"$contentname\"\n";
        $attachment .= "Content-Transfer-Encoding: $contenttransferencoding\n";
        $attachment .= "\n".$content."\n";
    } else {
        $attachment = "";
    }
}


