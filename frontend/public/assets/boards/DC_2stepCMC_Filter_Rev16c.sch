<?xml version="1.0" encoding="utf-8"?>
<!DOCTYPE eagle SYSTEM "eagle.dtd">
<eagle version="6.6.0">
<drawing>
<settings>
<setting alwaysvectorfont="yes"/>
<setting verticaltext="up"/>
</settings>
<grid distance="0.1" unitdist="inch" unit="inch" style="lines" multiple="1" display="no" altdistance="0.01" altunitdist="inch" altunit="inch"/>
<layers>
<layer number="1" name="Top" color="4" fill="1" visible="no" active="no"/>
<layer number="2" name="Route2" color="1" fill="3" visible="no" active="no"/>
<layer number="3" name="Route3" color="4" fill="3" visible="no" active="no"/>
<layer number="4" name="Route4" color="1" fill="4" visible="no" active="no"/>
<layer number="5" name="Route5" color="4" fill="4" visible="no" active="no"/>
<layer number="6" name="Route6" color="1" fill="8" visible="no" active="no"/>
<layer number="7" name="Route7" color="4" fill="8" visible="no" active="no"/>
<layer number="8" name="Route8" color="1" fill="2" visible="no" active="no"/>
<layer number="9" name="Route9" color="4" fill="2" visible="no" active="no"/>
<layer number="10" name="Route10" color="1" fill="7" visible="no" active="no"/>
<layer number="11" name="Route11" color="4" fill="7" visible="no" active="no"/>
<layer number="12" name="Route12" color="1" fill="5" visible="no" active="no"/>
<layer number="13" name="Route13" color="4" fill="5" visible="no" active="no"/>
<layer number="14" name="Route14" color="1" fill="6" visible="no" active="no"/>
<layer number="15" name="Route15" color="4" fill="6" visible="no" active="no"/>
<layer number="16" name="Bottom" color="1" fill="1" visible="no" active="no"/>
<layer number="17" name="Pads" color="2" fill="1" visible="no" active="no"/>
<layer number="18" name="Vias" color="2" fill="1" visible="no" active="no"/>
<layer number="19" name="Unrouted" color="6" fill="1" visible="no" active="no"/>
<layer number="20" name="Dimension" color="15" fill="1" visible="no" active="no"/>
<layer number="21" name="tPlace" color="7" fill="1" visible="no" active="no"/>
<layer number="22" name="bPlace" color="7" fill="1" visible="no" active="no"/>
<layer number="23" name="tOrigins" color="15" fill="1" visible="no" active="no"/>
<layer number="24" name="bOrigins" color="15" fill="1" visible="no" active="no"/>
<layer number="25" name="tNames" color="7" fill="1" visible="no" active="no"/>
<layer number="26" name="bNames" color="7" fill="1" visible="no" active="no"/>
<layer number="27" name="tValues" color="7" fill="1" visible="no" active="no"/>
<layer number="28" name="bValues" color="7" fill="1" visible="no" active="no"/>
<layer number="29" name="tStop" color="7" fill="3" visible="no" active="no"/>
<layer number="30" name="bStop" color="7" fill="6" visible="no" active="no"/>
<layer number="31" name="tCream" color="7" fill="4" visible="no" active="no"/>
<layer number="32" name="bCream" color="7" fill="5" visible="no" active="no"/>
<layer number="33" name="tFinish" color="6" fill="3" visible="no" active="no"/>
<layer number="34" name="bFinish" color="6" fill="6" visible="no" active="no"/>
<layer number="35" name="tGlue" color="7" fill="4" visible="no" active="no"/>
<layer number="36" name="bGlue" color="7" fill="5" visible="no" active="no"/>
<layer number="37" name="tTest" color="7" fill="1" visible="no" active="no"/>
<layer number="38" name="bTest" color="7" fill="1" visible="no" active="no"/>
<layer number="39" name="tKeepout" color="4" fill="11" visible="no" active="no"/>
<layer number="40" name="bKeepout" color="1" fill="11" visible="no" active="no"/>
<layer number="41" name="tRestrict" color="4" fill="10" visible="no" active="no"/>
<layer number="42" name="bRestrict" color="1" fill="10" visible="no" active="no"/>
<layer number="43" name="vRestrict" color="2" fill="10" visible="no" active="no"/>
<layer number="44" name="Drills" color="7" fill="1" visible="no" active="no"/>
<layer number="45" name="Holes" color="7" fill="1" visible="no" active="no"/>
<layer number="46" name="Milling" color="3" fill="1" visible="no" active="no"/>
<layer number="47" name="Measures" color="7" fill="1" visible="no" active="no"/>
<layer number="48" name="Document" color="7" fill="1" visible="no" active="no"/>
<layer number="49" name="Reference" color="7" fill="1" visible="no" active="no"/>
<layer number="50" name="dxf" color="7" fill="1" visible="no" active="no"/>
<layer number="51" name="tDocu" color="14" fill="1" visible="no" active="no"/>
<layer number="52" name="bDocu" color="7" fill="1" visible="no" active="no"/>
<layer number="53" name="tPadExt" color="7" fill="1" visible="no" active="no"/>
<layer number="54" name="bPadExt" color="1" fill="1" visible="no" active="no"/>
<layer number="90" name="Modules" color="7" fill="1" visible="yes" active="yes"/>
<layer number="91" name="Nets" color="2" fill="1" visible="yes" active="yes"/>
<layer number="92" name="Busses" color="1" fill="1" visible="yes" active="yes"/>
<layer number="93" name="Pins" color="2" fill="1" visible="no" active="yes"/>
<layer number="94" name="Symbols" color="4" fill="1" visible="yes" active="yes"/>
<layer number="95" name="Names" color="7" fill="1" visible="yes" active="yes"/>
<layer number="96" name="Values" color="7" fill="1" visible="yes" active="yes"/>
<layer number="97" name="Info" color="7" fill="1" visible="yes" active="yes"/>
<layer number="98" name="Guide" color="6" fill="1" visible="yes" active="yes"/>
<layer number="250" name="Descript" color="3" fill="1" visible="no" active="no"/>
<layer number="251" name="SMDround" color="12" fill="11" visible="no" active="no"/>
</layers>
<schematic xreflabel="%F%N/%S.%C%R" xrefpart="/%S.%C%R">
<libraries>
<library name="Wurth_Elektronik_Passive_Capacitors_rev15a">
<description>&lt;BR&gt;Wurth Elektronik - Electrolytic Capacitors,Ceramic Capacitors &amp; Film Capacitors&lt;br&gt;&lt;Hr&gt;

&lt;BR&gt;
&lt;TABLE BORDER=0 CELLSPACING=0 CELLPADDING=0&gt;
&lt;TR&gt;   
&lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;BR&gt;&lt;br&gt;
      &amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp; &amp;nbsp;&lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
&lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;br&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
    &lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt; &lt;FONT FACE=ARIAL SIZE=3&gt;&lt;br&gt;
      ---------------------------&lt;BR&gt;
&lt;B&gt;&lt;I&gt;&lt;span style='font-size:26pt;
  color:#FF6600;'&gt;WE &lt;/span&gt;&lt;/i&gt;&lt;/b&gt;
&lt;BR&gt;
      ---------------------------&lt;BR&gt;&lt;b&gt;Würth Elektronik&lt;/b&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
    &lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;br&gt;
      ---------O---&lt;BR&gt;
      ----O--------&lt;BR&gt;
      ---------O---&lt;BR&gt;
      ----O--------&lt;BR&gt;
      ---------O---&lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
   
&lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;BR&gt;
      &amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp; &amp;nbsp;&lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
  &lt;/TR&gt;

  &lt;TR&gt;
    &lt;TD COLSPAN=7&gt;&amp;nbsp;
    &lt;/TD&gt;
  &lt;/TR&gt;
  
&lt;/TABLE&gt;
&lt;B&gt;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;More than you expect&lt;BR&gt;&lt;BR&gt;&lt;BR&gt;&lt;/B&gt;

&lt;HR&gt;&lt;BR&gt;
&lt;b&gt;Würth Elektronik eiSos GmbH &amp; Co. KG&lt;/b&gt;&lt;br&gt;
EMC &amp; Inductive Solutions&lt;br&gt;

Max-Eyth-Str.1&lt;br&gt;
D-74638 Waldenburg&lt;br&gt;
&lt;br&gt;
Tel: +49 (0)7942-945-0&lt;br&gt;
Fax:+49 (0)7942-945-5000&lt;br&gt;
&lt;br&gt;
&lt;a href="http://www.we-online.com/eagle"&gt;http://www.we-online.com/eagle &lt;/a&gt;&lt;br&gt;
&lt;a href="mailto:libraries@we-online.com"&gt;libraries@we-online.com&lt;/a&gt; &lt;BR&gt;&lt;BR&gt;
&lt;br&gt;&lt;HR&gt;&lt;BR&gt;
Neither CadSoft nor WE-eiCap does warrant that this library is error-free or &lt;br&gt;
that it meets your specific requirements.&lt;br&gt;&lt;BR&gt;
Please contact us for more information.&lt;br&gt;&lt;BR&gt;&lt;br&gt;

Eagle Version 6, Library Revision 2015a, 08.04.2015&lt;br&gt;
&lt;HR&gt;
Copyright: Würth Elektronik</description>
<packages>
<package name="WCAP-CSGP_0402">
<description>&lt;b&gt;WCAP-CSGP_0402

&lt;br&gt;&lt;br&gt;&lt;/b&gt;size code LxW; 1 x 0.5 ;</description>
<smd name="1" x="-0.5" y="0" dx="0.5" dy="0.5" layer="1"/>
<smd name="2" x="0.5" y="0" dx="0.5" dy="0.5" layer="1"/>
<wire x1="-0.5" y1="0.25" x2="-0.5" y2="-0.25" width="0.127" layer="51"/>
<wire x1="0.5" y1="-0.25" x2="0.5" y2="0.25" width="0.127" layer="51"/>
<wire x1="-0.5" y1="0.25" x2="-0.25" y2="0.25" width="0.127" layer="51"/>
<wire x1="-0.5" y1="-0.25" x2="-0.25" y2="-0.25" width="0.127" layer="51"/>
<wire x1="0.25" y1="-0.25" x2="0.5" y2="-0.25" width="0.127" layer="51"/>
<wire x1="0.25" y1="0.25" x2="0.5" y2="0.25" width="0.127" layer="51"/>
<wire x1="-0.25" y1="0.25" x2="0.25" y2="0.25" width="0.127" layer="21"/>
<wire x1="-0.25" y1="-0.25" x2="0.25" y2="-0.25" width="0.127" layer="21"/>
<wire x1="-1" y1="0.5" x2="1" y2="0.5" width="0.127" layer="39"/>
<wire x1="1" y1="0.5" x2="1" y2="-0.5" width="0.127" layer="39"/>
<wire x1="1" y1="-0.5" x2="-1" y2="-0.5" width="0.127" layer="39"/>
<wire x1="-1" y1="-0.5" x2="-1" y2="0.5" width="0.127" layer="39"/>
<text x="-1.25" y="0.75" size="0.4064" layer="25">&gt;NAME</text>
<text x="-1.25" y="-1.25" size="0.4064" layer="27">&gt;VALUE</text>
</package>
<package name="WCAP-CSGP_0603_REFLOW">
<description>&lt;b&gt;WCAP-CSGP_0603
&lt;br&gt;
&lt;br&gt;Solder type: Reflow
&lt;br&gt;&lt;br&gt;&lt;/b&gt;size code LxW; 1,6 x 0,8 ;</description>
<smd name="1" x="-0.75" y="0" dx="0.8" dy="0.8" layer="1"/>
<smd name="2" x="0.75" y="0" dx="0.8" dy="0.8" layer="1"/>
<wire x1="-0.8" y1="0.4" x2="-0.8" y2="-0.4" width="0.127" layer="51"/>
<wire x1="0.8" y1="-0.4" x2="0.8" y2="0.4" width="0.127" layer="51"/>
<wire x1="-0.8" y1="0.4" x2="-0.35" y2="0.4" width="0.127" layer="51"/>
<wire x1="-0.8" y1="-0.4" x2="-0.35" y2="-0.4" width="0.127" layer="51"/>
<wire x1="0.35" y1="-0.4" x2="0.8" y2="-0.4" width="0.127" layer="51"/>
<wire x1="0.35" y1="0.4" x2="0.8" y2="0.4" width="0.127" layer="51"/>
<wire x1="-1.4" y1="0.65" x2="1.4" y2="0.65" width="0.127" layer="39"/>
<wire x1="1.4" y1="0.65" x2="1.4" y2="-0.65" width="0.127" layer="39"/>
<wire x1="-1.4" y1="-0.65" x2="-1.4" y2="0.65" width="0.127" layer="39"/>
<text x="-1.25" y="1" size="0.4064" layer="25">&gt;NAME</text>
<text x="-1.25" y="-1.4" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-0.35" y1="0.4" x2="0.35" y2="0.4" width="0.127" layer="21"/>
<wire x1="-0.35" y1="-0.4" x2="0.35" y2="-0.4" width="0.127" layer="21"/>
<wire x1="-1.4" y1="-0.65" x2="1.4" y2="-0.65" width="0.127" layer="39"/>
</package>
<package name="WCAP-CSGP_0603_WAVE">
<description>&lt;b&gt;WCAP-CSGP_0603
&lt;br&gt;
&lt;b&gt;&lt;br&gt;Solder type: Wave

&lt;br&gt;&lt;/b&gt;&lt;/b&gt;&lt;br&gt;size code LxW; 1.6 x 0.8 ;</description>
<smd name="1" x="-0.85" y="0" dx="0.7" dy="0.8" layer="1"/>
<smd name="2" x="0.85" y="0" dx="0.7" dy="0.8" layer="1"/>
<wire x1="-0.8" y1="0.4" x2="-0.8" y2="-0.4" width="0.127" layer="51"/>
<wire x1="0.8" y1="-0.4" x2="0.8" y2="0.4" width="0.127" layer="51"/>
<wire x1="-0.8" y1="0.4" x2="-0.5" y2="0.4" width="0.127" layer="51"/>
<wire x1="-0.8" y1="-0.4" x2="-0.5" y2="-0.4" width="0.127" layer="51"/>
<wire x1="0.5" y1="-0.4" x2="0.8" y2="-0.4" width="0.127" layer="51"/>
<wire x1="0.5" y1="0.4" x2="0.8" y2="0.4" width="0.127" layer="51"/>
<wire x1="-1.45" y1="0.65" x2="1.45" y2="0.65" width="0.127" layer="39"/>
<wire x1="1.45" y1="0.65" x2="1.45" y2="-0.65" width="0.127" layer="39"/>
<wire x1="-1.45" y1="-0.65" x2="-1.45" y2="0.65" width="0.127" layer="39"/>
<text x="-1.25" y="1" size="0.4064" layer="25">&gt;NAME</text>
<text x="-1.25" y="-1.4" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-0.5" y1="0.4" x2="0.5" y2="0.4" width="0.127" layer="21"/>
<wire x1="-0.5" y1="-0.4" x2="0.5" y2="-0.4" width="0.127" layer="21"/>
<wire x1="-1.45" y1="-0.65" x2="1.45" y2="-0.65" width="0.127" layer="39"/>
</package>
<package name="WCAP-CSGP_0805_REFLOW">
<description>&lt;b&gt;WCAP-CSGP_0805
&lt;br&gt;&lt;br&gt;Solder type: Reflow

&lt;br&gt;&lt;br&gt;&lt;/b&gt;size code LxW; 2 x 1.25 ;</description>
<smd name="1" x="-0.95" y="0" dx="0.9" dy="1.3" layer="1"/>
<smd name="2" x="0.95" y="0" dx="0.9" dy="1.3" layer="1"/>
<wire x1="-1" y1="0.625" x2="-1" y2="-0.625" width="0.127" layer="51"/>
<wire x1="1" y1="-0.625" x2="1" y2="0.625" width="0.127" layer="51"/>
<wire x1="-1" y1="0.625" x2="-0.5" y2="0.625" width="0.127" layer="51"/>
<wire x1="-1" y1="-0.625" x2="-0.5" y2="-0.625" width="0.127" layer="51"/>
<wire x1="0.5" y1="-0.625" x2="1" y2="-0.625" width="0.127" layer="51"/>
<wire x1="0.5" y1="0.625" x2="1" y2="0.625" width="0.127" layer="51"/>
<wire x1="-1.65" y1="0.9" x2="1.65" y2="0.9" width="0.127" layer="39"/>
<wire x1="1.65" y1="0.9" x2="1.65" y2="-0.9" width="0.127" layer="39"/>
<wire x1="-1.65" y1="-0.9" x2="-1.65" y2="0.9" width="0.127" layer="39"/>
<text x="-1.5" y="1.4" size="0.4064" layer="25">&gt;NAME</text>
<text x="-1.5" y="-1.8" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-0.5" y1="0.625" x2="0.5" y2="0.625" width="0.127" layer="21"/>
<wire x1="-1.65" y1="-0.9" x2="1.65" y2="-0.9" width="0.127" layer="39"/>
<wire x1="-0.5" y1="-0.625" x2="0.5" y2="-0.625" width="0.127" layer="21"/>
</package>
<package name="WCAP-CSGP_0805_WAVE">
<description>&lt;b&gt;WCAP-CSGP_0805
&lt;br&gt;
&lt;br&gt;Solder type: Wave

&lt;br&gt;&lt;br&gt;&lt;/b&gt;size code LxW: 2 x 1.25 ;</description>
<smd name="1" x="-1.15" y="0" dx="0.9" dy="1.3" layer="1"/>
<smd name="2" x="1.15" y="0" dx="0.9" dy="1.3" layer="1"/>
<wire x1="-1" y1="0.625" x2="-1" y2="-0.625" width="0.127" layer="51"/>
<wire x1="1" y1="-0.625" x2="1" y2="0.625" width="0.127" layer="51"/>
<wire x1="-1" y1="0.625" x2="-0.7" y2="0.625" width="0.127" layer="51"/>
<wire x1="-1" y1="-0.625" x2="-0.7" y2="-0.625" width="0.127" layer="51"/>
<wire x1="0.7" y1="-0.625" x2="1" y2="-0.625" width="0.127" layer="51"/>
<wire x1="0.7" y1="0.625" x2="1" y2="0.625" width="0.127" layer="51"/>
<wire x1="-1.85" y1="0.9" x2="1.85" y2="0.9" width="0.127" layer="39"/>
<wire x1="1.85" y1="0.9" x2="1.85" y2="-0.9" width="0.127" layer="39"/>
<wire x1="-1.85" y1="-0.9" x2="-1.85" y2="0.9" width="0.127" layer="39"/>
<text x="-1.5" y="1.4" size="0.4064" layer="25">&gt;NAME</text>
<text x="-1.5" y="-1.8" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-0.7" y1="0.625" x2="0.7" y2="0.625" width="0.127" layer="21"/>
<wire x1="-1.85" y1="-0.9" x2="1.85" y2="-0.9" width="0.127" layer="39"/>
<wire x1="-0.7" y1="-0.625" x2="0.7" y2="-0.625" width="0.127" layer="21"/>
</package>
<package name="WCAP-CSGP_1206">
<description>&lt;b&gt;&lt;br&gt;WCAP-CSGP_1206
&lt;br&gt;
&lt;br&gt;&lt;/b&gt; size code LxW; 3.2 x 1.6 ;</description>
<smd name="1" x="-1.55" y="0" dx="0.9" dy="1.6" layer="1"/>
<smd name="2" x="1.55" y="0" dx="0.9" dy="1.6" layer="1"/>
<wire x1="-1.6" y1="0.8" x2="-1.6" y2="-0.8" width="0.127" layer="51"/>
<wire x1="1.6" y1="-0.8" x2="1.6" y2="0.8" width="0.127" layer="51"/>
<wire x1="-1.6" y1="0.8" x2="-1.1" y2="0.8" width="0.127" layer="51"/>
<wire x1="-1.6" y1="-0.8" x2="-1.1" y2="-0.8" width="0.127" layer="51"/>
<wire x1="1.1" y1="-0.8" x2="1.6" y2="-0.8" width="0.127" layer="51"/>
<wire x1="1.1" y1="0.8" x2="1.6" y2="0.8" width="0.127" layer="51"/>
<wire x1="-2.25" y1="1.05" x2="2.25" y2="1.05" width="0.127" layer="39"/>
<wire x1="2.25" y1="1.05" x2="2.25" y2="-1.05" width="0.127" layer="39"/>
<wire x1="-2.25" y1="-1.05" x2="-2.25" y2="1.05" width="0.127" layer="39"/>
<text x="-1.5" y="1.4" size="0.4064" layer="25">&gt;NAME</text>
<text x="-1.5" y="-1.8" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-1.1" y1="0.8" x2="1.1" y2="0.8" width="0.127" layer="21"/>
<wire x1="-2.25" y1="-1.05" x2="2.25" y2="-1.05" width="0.127" layer="39"/>
<wire x1="-1.1" y1="-0.8" x2="1.1" y2="-0.8" width="0.127" layer="21"/>
</package>
<package name="WCAP-CSGP_1210">
<description>&lt;b&gt;WCAP-CSGP_1210
&lt;br&gt;
&lt;/b&gt;&lt;br&gt; size code LxW; 3.2 x 2.5 ;</description>
<smd name="1" x="-1.55" y="0" dx="0.9" dy="2.5" layer="1"/>
<smd name="2" x="1.55" y="0" dx="0.9" dy="2.5" layer="1"/>
<wire x1="-1.6" y1="1.25" x2="-1.6" y2="-1.25" width="0.127" layer="51"/>
<wire x1="1.6" y1="-1.25" x2="1.6" y2="1.25" width="0.127" layer="51"/>
<wire x1="-1.6" y1="1.25" x2="-1.1" y2="1.25" width="0.127" layer="51"/>
<wire x1="-1.6" y1="-1.25" x2="-1.1" y2="-1.25" width="0.127" layer="51"/>
<wire x1="1.1" y1="-1.25" x2="1.6" y2="-1.25" width="0.127" layer="51"/>
<wire x1="1.1" y1="1.25" x2="1.6" y2="1.25" width="0.127" layer="51"/>
<wire x1="-2.25" y1="1.5" x2="2.25" y2="1.5" width="0.127" layer="39"/>
<wire x1="2.25" y1="1.5" x2="2.25" y2="-1.5" width="0.127" layer="39"/>
<wire x1="-2.25" y1="-1.5" x2="-2.25" y2="1.5" width="0.127" layer="39"/>
<text x="-2" y="1.8" size="0.4064" layer="25">&gt;NAME</text>
<text x="-2" y="-2.2" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-1.1" y1="1.25" x2="1.1" y2="1.25" width="0.127" layer="21"/>
<wire x1="-2.25" y1="-1.5" x2="2.25" y2="-1.5" width="0.127" layer="39"/>
<wire x1="-1.1" y1="-1.25" x2="1.1" y2="-1.25" width="0.127" layer="21"/>
</package>
<package name="WCAP-CSGP_1812">
<description>&lt;b&gt;WCAP-CSGP_1812
&lt;br&gt;
&lt;/b&gt;&lt;br&gt;size code LxW; 4.5 x 3.2 ;</description>
<smd name="1" x="-2.2" y="0" dx="0.9" dy="3.8" layer="1"/>
<smd name="2" x="2.2" y="0" dx="0.9" dy="3.8" layer="1"/>
<wire x1="-2.25" y1="1.9" x2="-2.25" y2="-1.9" width="0.127" layer="51"/>
<wire x1="2.25" y1="-1.9" x2="2.25" y2="1.9" width="0.127" layer="51"/>
<wire x1="-2.25" y1="1.9" x2="-1.75" y2="1.9" width="0.127" layer="51"/>
<wire x1="-2.25" y1="-1.9" x2="-1.75" y2="-1.9" width="0.127" layer="51"/>
<wire x1="1.75" y1="-1.9" x2="2.25" y2="-1.9" width="0.127" layer="51"/>
<wire x1="1.75" y1="1.9" x2="2.25" y2="1.9" width="0.127" layer="51"/>
<wire x1="-2.9" y1="2.15" x2="2.9" y2="2.15" width="0.127" layer="39"/>
<wire x1="2.9" y1="2.15" x2="2.9" y2="-2.15" width="0.127" layer="39"/>
<wire x1="-2.9" y1="-2.15" x2="-2.9" y2="2.15" width="0.127" layer="39"/>
<text x="-2.65" y="2.5" size="0.4064" layer="25">&gt;NAME</text>
<text x="-2.65" y="-2.9" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-1.75" y1="1.9" x2="1.75" y2="1.9" width="0.127" layer="21"/>
<wire x1="-2.9" y1="-2.15" x2="2.9" y2="-2.15" width="0.127" layer="39"/>
<wire x1="-1.75" y1="-1.9" x2="1.75" y2="-1.9" width="0.127" layer="21"/>
</package>
<package name="WCAP-CSSA_1808">
<description>&lt;b&gt;WCAP-CSSA_1808
&lt;br&gt;
&lt;/b&gt;&lt;br&gt;size code LxW; 4.5 x 2 ;</description>
<smd name="1" x="-2.175" y="0" dx="1.05" dy="2.3" layer="1"/>
<smd name="2" x="2.175" y="0" dx="1.05" dy="2.3" layer="1"/>
<wire x1="-2.25" y1="1" x2="-2.25" y2="-1" width="0.127" layer="51"/>
<wire x1="2.25" y1="-1" x2="2.25" y2="1" width="0.127" layer="51"/>
<wire x1="-2.25" y1="1" x2="-1.65" y2="1" width="0.127" layer="51"/>
<wire x1="-2.25" y1="-1" x2="-1.65" y2="-1" width="0.127" layer="51"/>
<wire x1="1.65" y1="-1" x2="2.25" y2="-1" width="0.127" layer="51"/>
<wire x1="1.65" y1="1" x2="2.25" y2="1" width="0.127" layer="51"/>
<wire x1="-2.925" y1="1.4" x2="2.925" y2="1.4" width="0.127" layer="39"/>
<wire x1="2.925" y1="1.4" x2="2.925" y2="-1.4" width="0.127" layer="39"/>
<wire x1="-2.925" y1="-1.4" x2="-2.925" y2="1.4" width="0.127" layer="39"/>
<text x="-2.65" y="2.5" size="0.4064" layer="25">&gt;NAME</text>
<text x="-2.65" y="-2.9" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-1.65" y1="1" x2="1.65" y2="1" width="0.127" layer="21"/>
<wire x1="-2.925" y1="-1.4" x2="2.925" y2="-1.4" width="0.127" layer="39"/>
<wire x1="-1.65" y1="-1" x2="1.65" y2="-1" width="0.127" layer="21"/>
</package>
<package name="WCAP-CSSA_1812">
<description>&lt;b&gt;WCAP-CSSA_1812
&lt;br&gt;
&lt;/b&gt;&lt;br&gt;size code LxW ; 4.5 x 3.2 ;</description>
<smd name="1" x="-2.2" y="0" dx="0.9" dy="3.8" layer="1"/>
<smd name="2" x="2.2" y="0" dx="0.9" dy="3.8" layer="1"/>
<wire x1="-2.25" y1="1.6" x2="-2.25" y2="-1.6" width="0.127" layer="51"/>
<wire x1="2.25" y1="-1.6" x2="2.25" y2="1.6" width="0.127" layer="51"/>
<wire x1="-2.25" y1="1.6" x2="-1.75" y2="1.6" width="0.127" layer="51"/>
<wire x1="-2.25" y1="-1.6" x2="-1.75" y2="-1.6" width="0.127" layer="51"/>
<wire x1="1.75" y1="-1.6" x2="2.25" y2="-1.6" width="0.127" layer="51"/>
<wire x1="1.75" y1="1.6" x2="2.25" y2="1.6" width="0.127" layer="51"/>
<wire x1="-2.9" y1="2.15" x2="2.9" y2="2.15" width="0.127" layer="39"/>
<wire x1="2.9" y1="2.15" x2="2.9" y2="-2.15" width="0.127" layer="39"/>
<wire x1="-2.9" y1="-2.15" x2="-2.9" y2="2.15" width="0.127" layer="39"/>
<text x="-2.65" y="2.5" size="0.4064" layer="25">&gt;NAME</text>
<text x="-2.65" y="-2.9" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-1.75" y1="1.6" x2="1.75" y2="1.6" width="0.127" layer="21"/>
<wire x1="-2.9" y1="-2.15" x2="2.9" y2="-2.15" width="0.127" layer="39"/>
<wire x1="-1.75" y1="-1.6" x2="1.75" y2="-1.6" width="0.127" layer="21"/>
</package>
<package name="WCAP-CSSA_2211">
<description>&lt;b&gt;WCAP-CSSA_2211
&lt;br&gt;
&lt;/b&gt;&lt;br&gt;size code LxW ; 5.7 x 2.8 ;</description>
<smd name="1" x="-2.825" y="0" dx="1.35" dy="3.7" layer="1"/>
<smd name="2" x="2.825" y="0" dx="1.35" dy="3.7" layer="1"/>
<wire x1="-2.85" y1="1.4" x2="-2.85" y2="-1.4" width="0.127" layer="51"/>
<wire x1="2.85" y1="-1.4" x2="2.85" y2="1.4" width="0.127" layer="51"/>
<wire x1="-2.85" y1="1.4" x2="-2.15" y2="1.4" width="0.127" layer="51"/>
<wire x1="-2.85" y1="-1.4" x2="-2.15" y2="-1.4" width="0.127" layer="51"/>
<wire x1="2.15" y1="-1.4" x2="2.85" y2="-1.4" width="0.127" layer="51"/>
<wire x1="2.15" y1="1.4" x2="2.85" y2="1.4" width="0.127" layer="51"/>
<wire x1="-3.75" y1="2.1" x2="3.75" y2="2.1" width="0.127" layer="39"/>
<wire x1="3.75" y1="2.1" x2="3.75" y2="-2.1" width="0.127" layer="39"/>
<wire x1="-3.75" y1="-2.1" x2="-3.75" y2="2.1" width="0.127" layer="39"/>
<text x="-2.65" y="2.5" size="0.4064" layer="25">&gt;NAME</text>
<text x="-2.65" y="-2.9" size="0.4064" layer="27">&gt;VALUE</text>
<wire x1="-2.15" y1="1.4" x2="2.15" y2="1.4" width="0.127" layer="21"/>
<wire x1="-3.75" y1="-2.1" x2="3.75" y2="-2.1" width="0.127" layer="39"/>
<wire x1="-2.15" y1="-1.4" x2="2.15" y2="-1.4" width="0.127" layer="21"/>
</package>
</packages>
<symbols>
<symbol name="C_NON-POLARIZED">
<text x="2.794" y="4.191" size="1.778" layer="95">&gt;NAME</text>
<text x="2.794" y="-3.429" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1" x="0" y="-2.54" visible="pad" length="short" direction="pas" rot="R90"/>
<pin name="2" x="0" y="5.08" visible="pad" length="short" direction="pas" rot="R270"/>
<rectangle x1="-1.905" y1="1.905" x2="1.905" y2="2.54" layer="94"/>
<rectangle x1="-1.905" y1="0" x2="1.905" y2="0.635" layer="94"/>
</symbol>
</symbols>
<devicesets>
<deviceset name="WCAP-CSGP" prefix="C" uservalue="yes">
<description>&lt;b&gt; WCAP-CSGP Ceramic Capacitors
&lt;br&gt;
&lt;br&gt;
&lt;br&gt;&lt;b&gt;Characteristics
&lt;/b&gt;&lt;br&gt;
&lt;/b&gt;&lt;br&gt;Multilayer Ceramic Chip Capacitor
&lt;br&gt;Recommended soldering:Reflow, for 0603 and 0805 wave soldering is also allowed
&lt;br&gt;Operating temperature:-55 °C to +125 °C;
&lt;br&gt;Ceramic characteristics: Class I - NPO ; Class II -X7R, X5R
&lt;br&gt;High performance ceramic
&lt;br&gt;High capacitance stability
&lt;br&gt;Minimal aging 
&lt;br&gt;Termination:Cu/Ni/Sn
&lt;br&gt;


&lt;br&gt;&lt;a href="http://katalog.we-online.de/media/images/eisos/WCAP-CSGP_pf2.jpg" title="Enlarge picture"&gt;
&lt;img src="http://katalog.we-online.de/media/thumbs2/eisos/thb_WCAP-CSGP_pf2.jpg" width="320"&gt;&lt;/a&gt;&lt;p&gt;
Details see: &lt;a href="http://katalog.we-online.de/en/pbs/WCAP-CSGP/?m"&gt;http://katalog.we-online.de/en/pbs/WCAP-CSGP/?m
&lt;/a&gt;&lt;p&gt;Created:  2015-01-28
&lt;br&gt;2015 (C) Wurth Elektronik</description>
<gates>
<gate name="G$1" symbol="C_NON-POLARIZED" x="0" y="0"/>
</gates>
<devices>
<device name="_0402" package="WCAP-CSGP_0402">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_0603-REFLOW" package="WCAP-CSGP_0603_REFLOW">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_0603-WAVE" package="WCAP-CSGP_0603_WAVE">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_0805-REFLOW" package="WCAP-CSGP_0805_REFLOW">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_0805-WAVE" package="WCAP-CSGP_0805_WAVE">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_1206" package="WCAP-CSGP_1206">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_1210" package="WCAP-CSGP_1210">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_1812" package="WCAP-CSGP_1812">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="WCAP-CSSA" prefix="C" uservalue="yes">
<description>&lt;b&gt;&lt;br&gt;WCAP-CSSA Ceramic Capacitors
&lt;br&gt;
&lt;br&gt;
&lt;b&gt;&lt;br&gt;Characteristics
&lt;/b&gt;&lt;br&gt;
&lt;/b&gt;&lt;br&gt; Safety Multilayer Ceramic Chip Capacitor
&lt;br&gt;Recommended soldering: Reflow 
&lt;br&gt;Operating temperature: -55 °C to +125 °C
&lt;br&gt;NPO Capacitance characteristics: ±30ppm/°C; ±0.54%/°C
&lt;br&gt;X7R capacitance characteristics: ±15%
&lt;br&gt;Rated voltage:250V AC
&lt;br&gt;TUV/UL certified high performance ceramic
&lt;br&gt; High capacitance stability 
&lt;br&gt;Termination:Ag/Ni/Sn
&lt;br&gt;


&lt;br&gt;&lt;a href="http://katalog.we-online.de/media/images/eisos/WCAP-CSSA_pf2.jpg" title="Enlarge picture"&gt;
&lt;img src="http://katalog.we-online.de/media/thumbs2/eisos/thb_WCAP-CSSA_pf2.jpg" width="320"&gt;&lt;/a&gt;&lt;p&gt;
Details see: &lt;a href="http://katalog.we-online.de/en/pbs/WCAP-CSSA/?m"&gt;http://katalog.we-online.de/en/pbs/WCAP-CSSA/?m
&lt;/a&gt;&lt;p&gt;Created:  2015-01-28
&lt;br&gt;2015 (C) Wurth Elektronik</description>
<gates>
<gate name="G$1" symbol="C_NON-POLARIZED" x="0" y="0"/>
</gates>
<devices>
<device name="_1808" package="WCAP-CSSA_1808">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_1812" package="WCAP-CSSA_1812">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_2211" package="WCAP-CSSA_2211">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
</devices>
</deviceset>
</devicesets>
</library>
<library name="Wurth_Elektronik_Electromechanic_Board_to_Board_Connectors_rev16a">
<description>&lt;BR&gt;Wurth Elektronik - Board to Board Connectors&lt;br&gt;&lt;Hr&gt;
&lt;BR&gt;&lt;BR&gt; 
&lt;TABLE BORDER=0 CELLSPACING=0 CELLPADDING=0&gt;
&lt;TR&gt;   
&lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;BR&gt;&lt;br&gt;
      &amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp; &amp;nbsp;&lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
&lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;br&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
    &lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt; &lt;FONT FACE=ARIAL SIZE=3&gt;&lt;br&gt;
      ---------------------------&lt;BR&gt;
&lt;B&gt;&lt;I&gt;&lt;span style='font-size:26pt;
  color:#FF6600;'&gt;WE &lt;/span&gt;&lt;/i&gt;&lt;/b&gt;
&lt;BR&gt;
      ---------------------------&lt;BR&gt;&lt;b&gt;Würth Elektronik&lt;/b&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
    &lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;br&gt;
      ---------O---&lt;BR&gt;
      ----O--------&lt;BR&gt;
      ---------O---&lt;BR&gt;
      ----O--------&lt;BR&gt;
      ---------O---&lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
   
&lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;BR&gt;
      &amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp; &amp;nbsp;&lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
  &lt;/TR&gt;

  &lt;TR&gt;
    &lt;TD COLSPAN=7&gt;&amp;nbsp;
    &lt;/TD&gt;
  &lt;/TR&gt;
  
&lt;/TABLE&gt;
&lt;B&gt;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;More than you expect&lt;BR&gt;&lt;BR&gt;&lt;BR&gt;&lt;/B&gt;

&lt;HR&gt;&lt;BR&gt;
&lt;b&gt;Würth Elektronik eiSos GmbH &amp; Co. KG&lt;/b&gt;&lt;br&gt;
EMC &amp; Inductive Solutions&lt;br&gt;

Max-Eyth-Str.1&lt;br&gt;
D-74638 Waldenburg&lt;br&gt;
&lt;br&gt;
Tel: +49 (0)7942-945-0&lt;br&gt;
Fax:+49 (0)7942-945-405&lt;br&gt;
&lt;br&gt;
&lt;a href="http://www.we-online.com/eagle"&gt;http://www.we-online.com/eagle&lt;/a&gt;&lt;br&gt;
&lt;a href="mailto:libraries@we-online.com"&gt;libraries@we-online.com&lt;/a&gt; &lt;BR&gt;&lt;BR&gt;
&lt;br&gt;&lt;HR&gt;&lt;BR&gt;
Neither CadSoft nor WE-eiSos does warrant that this library is error-free or &lt;br&gt;
that it meets your specific requirements.&lt;br&gt;&lt;BR&gt;
Please contact us for more information.&lt;br&gt;&lt;BR&gt;&lt;br&gt;
&lt;hr&gt;
Eagle Version 6, Library Revision 2016a, 2016-03-10
&lt;HR&gt;
Copyright: Würth Elektronik</description>
<packages>
<package name="61300111121">
<description>WR-PHD 2.54 mm Pin Header, 1 Pin</description>
<wire x1="-1.27" y1="1.26" x2="-1.27" y2="-1.27" width="0.127" layer="21"/>
<wire x1="-1.27" y1="-1.27" x2="1.27" y2="-1.27" width="0.127" layer="21"/>
<wire x1="1.27" y1="-1.27" x2="1.27" y2="1.26" width="0.127" layer="21"/>
<wire x1="1.27" y1="1.26" x2="-1.27" y2="1.26" width="0.127" layer="21"/>
<pad name="1" x="0" y="0" drill="1.1"/>
<text x="-6.1952" y="6.3221" size="1.27" layer="25">&gt;NAME</text>
<text x="-6.1952" y="-8.1002" size="1.27" layer="27">&gt;VALUE</text>
</package>
</packages>
<symbols>
<symbol name="1">
<wire x1="-1.651" y1="0.889" x2="-1.651" y2="-0.889" width="0.254" layer="94" curve="180" cap="flat"/>
<text x="-1.27" y="-0.762" size="1.778" layer="95">&gt;NAME</text>
<text x="-1" y="-3" size="1.778" layer="96">&gt;VALUE</text>
<pin name="1" x="-5.08" y="0" visible="pad" length="short" direction="pas"/>
</symbol>
</symbols>
<devicesets>
<deviceset name="61300111121" prefix="J" uservalue="yes">
<description>&lt;b&gt;WR-PHD 2.54 mm Pin Header, 1Pin&lt;/b&gt;=&gt;Code : Con_BTB_PHD_2.54_1_THT_61300111121
&lt;br&gt;&lt;a href="http://katalog.we-online.de/media/images/eican/Con_BTB_PHD_2.54_1_THT_6130xx11121_pf2.jpg" title="Enlarge picture"&gt;
&lt;img src="http://katalog.we-online.de/media/thumbs2/eican/thb_Con_BTB_PHD_2.54_1_THT_6130xx11121_pf2.jpg" width="320"&gt;&lt;/a&gt;&lt;p&gt;
Details see: &lt;a href="http://katalog.we-online.de/en/em/613_0xx_111_21"&gt;http://katalog.we-online.de/en/em/613_0xx_111_21&lt;/a&gt;&lt;p&gt;
Created 2014-05-29, Karrer Zheng&lt;br&gt;
2014 (C) Würth Elektronik</description>
<gates>
<gate name="G$1" symbol="1" x="0" y="0"/>
</gates>
<devices>
<device name="" package="61300111121">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
</devices>
</deviceset>
</devicesets>
</library>
<library name="supply1">
<description>&lt;b&gt;Supply Symbols&lt;/b&gt;&lt;p&gt;
 GND, VCC, 0V, +5V, -5V, etc.&lt;p&gt;
 Please keep in mind, that these devices are necessary for the
 automatic wiring of the supply signals.&lt;p&gt;
 The pin name defined in the symbol is identical to the net which is to be wired automatically.&lt;p&gt;
 In this library the device names are the same as the pin names of the symbols, therefore the correct signal names appear next to the supply symbols in the schematic.&lt;p&gt;
 &lt;author&gt;Created by librarian@cadsoft.de&lt;/author&gt;</description>
<packages>
</packages>
<symbols>
<symbol name="GND">
<wire x1="-1.905" y1="0" x2="1.905" y2="0" width="0.254" layer="94"/>
<text x="-2.54" y="-2.54" size="1.778" layer="96">&gt;VALUE</text>
<pin name="GND" x="0" y="2.54" visible="off" length="short" direction="sup" rot="R270"/>
</symbol>
</symbols>
<devicesets>
<deviceset name="GND" prefix="GND">
<description>&lt;b&gt;SUPPLY SYMBOL&lt;/b&gt;</description>
<gates>
<gate name="1" symbol="GND" x="0" y="0"/>
</gates>
<devices>
<device name="">
<technologies>
<technology name=""/>
</technologies>
</device>
</devices>
</deviceset>
</devicesets>
</library>
<library name="Wurth_Elektronik_Passive_rev16c">
<description>&lt;BR&gt;Wurth Elektronik - EMC Components, Power Magnetics, Signal &amp; Communications&lt;br&gt;&lt;Hr&gt;
&lt;BR&gt;&lt;BR&gt; 
&lt;TABLE BORDER=0 CELLSPACING=0 CELLPADDING=0&gt;
&lt;TR&gt;   
&lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;BR&gt;&lt;br&gt;
      &amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp; &amp;nbsp;&lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
&lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;br&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;
      -----&lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
    &lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt; &lt;FONT FACE=ARIAL SIZE=3&gt;&lt;br&gt;
      ---------------------------&lt;BR&gt;
&lt;B&gt;&lt;I&gt;&lt;span style='font-size:26pt;
  color:#FF6600;'&gt;WE &lt;/span&gt;&lt;/i&gt;&lt;/b&gt;
&lt;BR&gt;
      ---------------------------&lt;BR&gt;&lt;b&gt;Würth Elektronik&lt;/b&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
    &lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;br&gt;
      ---------O---&lt;BR&gt;
      ----O--------&lt;BR&gt;
      ---------O---&lt;BR&gt;
      ----O--------&lt;BR&gt;
      ---------O---&lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
   
&lt;TD BGCOLOR="#cccccc" ALIGN=CENTER&gt;&lt;FONT FACE=ARIAL SIZE=3&gt;&lt;BR&gt;
      &amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp; &amp;nbsp;&lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;
       &lt;BR&gt;&lt;BR&gt;&lt;/FONT&gt;
    &lt;/TD&gt;
  &lt;/TR&gt;

  &lt;TR&gt;
    &lt;TD COLSPAN=7&gt;&amp;nbsp;
    &lt;/TD&gt;
  &lt;/TR&gt;
  
&lt;/TABLE&gt;
&lt;B&gt;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;&amp;nbsp;More than you expect&lt;BR&gt;&lt;BR&gt;&lt;BR&gt;&lt;/B&gt;

&lt;HR&gt;&lt;BR&gt;
&lt;b&gt;Würth Elektronik eiSos GmbH &amp; Co. KG&lt;/b&gt;&lt;br&gt;
EMC &amp; Inductive Solutions&lt;br&gt;

Max-Eyth-Str.1&lt;br&gt;
D-74638 Waldenburg&lt;br&gt;
&lt;br&gt;
Tel: +49 (0)7942-945-0&lt;br&gt;
Fax:+49 (0)7942-945-5000&lt;br&gt;
&lt;br&gt;
&lt;a href="http://www.we-online.com/eagle"&gt;http://www.we-online.com/eagle&lt;/a&gt;&lt;br&gt;
&lt;a href="mailto:libraries@we-online.com"&gt;libraries@we-online.com&lt;/a&gt; &lt;BR&gt;&lt;BR&gt;
&lt;br&gt;&lt;HR&gt;&lt;BR&gt;
Neither CadSoft nor WE-eiSos does warrant that this library is error-free or &lt;br&gt;
that it meets your specific requirements.&lt;br&gt;&lt;BR&gt;
Please contact us for more information.&lt;br&gt;&lt;BR&gt;&lt;br&gt;

&lt;HR&gt;
Eagle Version 6, Library Revision 2016c, 2016-05-06&lt;br&gt;

&lt;HR&gt;
Copyright: Würth Elektronik</description>
<packages>
<package name="WE-UCF">
<description>&lt;b&gt;SMD Common Mode Line Filter&lt;/b&gt;&lt;br&gt;
Height 9.3+/-0.2 mm</description>
<smd name="7" x="-7.4" y="2.54" dx="2.8" dy="1.6" layer="1"/>
<smd name="6" x="-7.4" y="5.08" dx="2.8" dy="1.6" layer="1"/>
<smd name="5" x="7.4" y="5.08" dx="2.8" dy="1.6" layer="1"/>
<smd name="4" x="7.4" y="2.54" dx="2.8" dy="1.6" layer="1"/>
<smd name="9" x="-7.4" y="-2.54" dx="2.8" dy="1.6" layer="1"/>
<smd name="10" x="-7.4" y="-5.08" dx="2.8" dy="1.6" layer="1"/>
<smd name="1" x="7.4" y="-5.08" dx="2.8" dy="1.6" layer="1"/>
<smd name="2" x="7.4" y="-2.54" dx="2.8" dy="1.6" layer="1"/>
<wire x1="-7" y1="6.25" x2="-7" y2="-6.25" width="0.127" layer="51"/>
<wire x1="-7" y1="6.25" x2="7" y2="6.25" width="0.127" layer="21"/>
<wire x1="7" y1="6.25" x2="7" y2="-6.25" width="0.127" layer="51"/>
<wire x1="-7" y1="-6.25" x2="7" y2="-6.25" width="0.127" layer="21"/>
<wire x1="-9.05" y1="6.5" x2="-9.05" y2="-6.5" width="0.127" layer="39"/>
<wire x1="9.05" y1="6.5" x2="9.05" y2="-6.5" width="0.127" layer="39"/>
<wire x1="-9.05" y1="6.55" x2="9.05" y2="6.55" width="0.127" layer="39"/>
<wire x1="-9.05" y1="-6.5" x2="9.05" y2="-6.5" width="0.127" layer="39"/>
<text x="-8.89" y="7.62" size="1.27" layer="25">&gt;NAME</text>
<text x="-8.89" y="-8.89" size="1.27" layer="27">&gt;VALUE</text>
<rectangle x1="-7" y1="-6.25" x2="7" y2="6.25" layer="43"/>
</package>
<package name="WE-PBF_7427932">
<description>SMD EMI Suppression Ferrite Beads WE-PBF</description>
<wire x1="-4.4" y1="2.375" x2="-4.4" y2="-2.375" width="0.127" layer="51"/>
<wire x1="4.4" y1="2.375" x2="4.4" y2="-2.375" width="0.127" layer="51"/>
<wire x1="-3.5" y1="0" x2="3.5" y2="0" width="0.127" layer="51"/>
<wire x1="-4.4" y1="2.375" x2="4.4" y2="2.375" width="0.127" layer="21"/>
<wire x1="-4.4" y1="-2.375" x2="4.4" y2="-2.375" width="0.127" layer="21"/>
<smd name="1" x="-3.65" y="0" dx="3" dy="1.47" layer="1"/>
<smd name="2" x="3.65" y="0" dx="3" dy="1.47" layer="1"/>
<text x="-3.1" y="-4.15" size="1.27" layer="25">&gt;NAME</text>
<text x="-3.3" y="2.9" size="1.27" layer="27">&gt;VALUE</text>
<rectangle x1="-0.5" y1="-0.2" x2="0.5001" y2="0.2001" layer="51"/>
<wire x1="-5.4" y1="2.625" x2="-5.4" y2="-2.625" width="0.127" layer="39"/>
<wire x1="-5.4" y1="-2.625" x2="5.4" y2="-2.625" width="0.127" layer="39"/>
<wire x1="5.4" y1="-2.625" x2="5.4" y2="2.625" width="0.127" layer="39"/>
<wire x1="5.4" y1="2.625" x2="-5.4" y2="2.625" width="0.127" layer="39"/>
<wire x1="-2.15" y1="2.375" x2="-2.15" y2="-2.375" width="0.127" layer="43"/>
<wire x1="-2.15" y1="-2.375" x2="2.15" y2="-2.375" width="0.127" layer="43"/>
<wire x1="2.15" y1="-2.375" x2="2.15" y2="2.375" width="0.127" layer="43"/>
<wire x1="2.15" y1="2.375" x2="-2.15" y2="2.375" width="0.127" layer="43"/>
</package>
<package name="WE-PBF_7427930">
<description>SMD EMI Suppression Ferrite Beads WE-PBF</description>
<wire x1="-2.5" y1="1.5" x2="-2.5" y2="-1.5" width="0.127" layer="51"/>
<wire x1="2.5" y1="1.5" x2="2.5" y2="-1.5" width="0.127" layer="51"/>
<wire x1="-2.5" y1="1.5" x2="2.5" y2="1.5" width="0.127" layer="21"/>
<wire x1="-2.5" y1="-1.5" x2="2.5" y2="-1.5" width="0.127" layer="21"/>
<wire x1="-1.5" y1="0" x2="1.5" y2="0" width="0.127" layer="51"/>
<smd name="1" x="-1.8" y="0" dx="3" dy="1.47" layer="1"/>
<smd name="2" x="1.8" y="0" dx="3" dy="1.47" layer="1"/>
<text x="-3.5" y="-4.15" size="1.27" layer="25">&gt;NAME</text>
<text x="-3.5" y="2.95" size="1.27" layer="27">&gt;VALUE</text>
<rectangle x1="-0.2" y1="-0.15" x2="0.2001" y2="0.1501" layer="51"/>
<wire x1="-3.5" y1="1.75" x2="-3.5" y2="-1.75" width="0.127" layer="39"/>
<wire x1="-3.5" y1="-1.75" x2="3.5" y2="-1.75" width="0.127" layer="39"/>
<wire x1="3.5" y1="-1.75" x2="3.5" y2="1.75" width="0.127" layer="39"/>
<wire x1="3.5" y1="1.75" x2="-3.5" y2="1.75" width="0.127" layer="39"/>
</package>
<package name="WE-PBF_7427931">
<description>SMD EMI Suppression Ferrite Beads WE-PBF</description>
<wire x1="-4.75" y1="1.5" x2="-4.75" y2="-1.5" width="0.127" layer="51"/>
<wire x1="4.75" y1="1.5" x2="4.75" y2="-1.5" width="0.127" layer="51"/>
<wire x1="-4.75" y1="1.5" x2="4.75" y2="1.5" width="0.127" layer="21"/>
<wire x1="-4.75" y1="-1.5" x2="4.75" y2="-1.5" width="0.127" layer="21"/>
<wire x1="-3.8" y1="0" x2="3.8" y2="0" width="0.127" layer="51"/>
<smd name="1" x="-4" y="0" dx="3" dy="1.47" layer="1"/>
<smd name="2" x="4" y="0" dx="3" dy="1.47" layer="1"/>
<text x="-4.6" y="-4.25" size="1.27" layer="25">&gt;NAME</text>
<text x="-4.7" y="2.8" size="1.27" layer="27">&gt;VALUE</text>
<rectangle x1="-0.5" y1="-0.2" x2="0.5001" y2="0.2001" layer="51"/>
<wire x1="-3" y1="1.5" x2="-3" y2="-1.5" width="0.127" layer="43"/>
<wire x1="-3" y1="-1.5" x2="3" y2="-1.5" width="0.127" layer="43"/>
<wire x1="3" y1="-1.5" x2="3" y2="1.5" width="0.127" layer="43"/>
<wire x1="3" y1="1.5" x2="-3" y2="1.5" width="0.127" layer="43"/>
<wire x1="-5.75" y1="1.75" x2="-5.75" y2="-1.75" width="0.127" layer="39"/>
<wire x1="-5.75" y1="-1.75" x2="5.75" y2="-1.75" width="0.127" layer="39"/>
<wire x1="5.75" y1="-1.75" x2="5.75" y2="1.75" width="0.127" layer="39"/>
<wire x1="5.75" y1="1.75" x2="-5.75" y2="1.75" width="0.127" layer="39"/>
</package>
</packages>
<symbols>
<symbol name="CM2W-H_1">
<description>&lt;b&gt;WE-CMBH&lt;br&gt;
Common Mode Power Line Choke</description>
<wire x1="5.08" y1="5.08" x2="2.54" y2="5.08" width="0.254" layer="94" curve="-180"/>
<wire x1="2.54" y1="5.08" x2="0" y2="5.08" width="0.254" layer="94" curve="-180"/>
<wire x1="0" y1="5.08" x2="-2.54" y2="5.08" width="0.254" layer="94" curve="-180"/>
<wire x1="-2.54" y1="5.08" x2="-5.08" y2="5.08" width="0.254" layer="94" curve="-180"/>
<wire x1="-5.08" y1="-5.08" x2="-2.54" y2="-5.08" width="0.254" layer="94" curve="-180"/>
<wire x1="-2.54" y1="-5.08" x2="0" y2="-5.08" width="0.254" layer="94" curve="-180"/>
<wire x1="0" y1="-5.08" x2="2.54" y2="-5.08" width="0.254" layer="94" curve="-180"/>
<wire x1="2.54" y1="-5.08" x2="5.08" y2="-5.08" width="0.254" layer="94" curve="-180"/>
<pin name="1" x="-7.62" y="5.08" visible="pad" length="short" direction="pas"/>
<pin name="2" x="7.62" y="5.08" visible="pad" length="short" direction="pas" rot="R180"/>
<pin name="4" x="-7.62" y="-5.08" visible="pad" length="short" direction="pas"/>
<pin name="3" x="7.62" y="-5.08" visible="pad" length="short" direction="pas" rot="R180"/>
<wire x1="-5.08" y1="2.54" x2="5.08" y2="2.54" width="0.254" layer="94"/>
<wire x1="-5.08" y1="-2.54" x2="5.08" y2="-2.54" width="0.254" layer="94"/>
<circle x="-6.28" y="1.905" radius="0.1" width="0.65" layer="94"/>
<circle x="-6.35" y="-1.905" radius="0.1" width="0.65" layer="94"/>
<text x="-9.42" y="7.25" size="1.778" layer="95">&gt;NAME</text>
<text x="-9.42" y="-9.12" size="1.778" layer="96">&gt;VALUE</text>
</symbol>
<symbol name="L-1W">
<wire x1="-5.08" y1="0" x2="-2.54" y2="0" width="0.254" layer="94" curve="-180"/>
<wire x1="-2.54" y1="0" x2="0" y2="0" width="0.254" layer="94" curve="-180"/>
<wire x1="0" y1="0" x2="2.54" y2="0" width="0.254" layer="94" curve="-180"/>
<wire x1="2.54" y1="0" x2="5.08" y2="0" width="0.254" layer="94" curve="-180"/>
<pin name="1" x="-7.62" y="0" visible="pad" length="short" direction="pas"/>
<pin name="2" x="7.62" y="0" visible="pad" length="short" direction="pas" rot="R180"/>
<text x="-7.62" y="2.54" size="1.778" layer="95">&gt;NAME</text>
<text x="-7.62" y="-2.54" size="1.778" layer="96">&gt;VALUE</text>
</symbol>
</symbols>
<devicesets>
<deviceset name="WE-UCF_4TURNS" prefix="L" uservalue="yes">
<description>&lt;B&gt;WE-UCF SMD Common Mode Line Filter
&lt;Br&gt;
&lt;br&gt;
&lt;br&gt;&lt;b&gt; Characteristics
&lt;br&gt;
&lt;br&gt;&lt;/b&gt;&lt;/b&gt; High inductance range
&lt;br&gt;
&lt;br&gt; High current range
&lt;br&gt;
&lt;br&gt; Small package
&lt;br&gt;
&lt;br&gt; Low profile
&lt;br&gt;
&lt;br&gt; Surface mount technology
&lt;br&gt; Wide range of filtering spectrum
&lt;br&gt;
&lt;br&gt;
&lt;br&gt;&lt;b&gt; Applications
&lt;br&gt;
&lt;Br&gt;&lt;/b&gt; Filtering
&lt;br&gt;
&lt;br&gt; DC power lines
&lt;br&gt;
&lt;br&gt; Buck-/Boost Converter filtering
&lt;br&gt;
&lt;br&gt; Data lines with low bitrate
&lt;br&gt;
&lt;br&gt; Heavily influenced lines
&lt;br&gt;
&lt;br&gt;
&lt;br&gt;
&lt;br&gt;&lt;a href="http://katalog.we-online.de/media/images/eisos/IndUCF_pf2.jpg" title="Enlarge picture"&gt;
&lt;img src="http://katalog.we-online.de/media/thumbs2/eisos/thb_IndUCF_pf2.jpg" width="320"&gt;&lt;/a&gt;&lt;p&gt;
Details see: &lt;a href="http://katalog.we-online.de/en/pbs/WE-UCF?"&gt;http://katalog.we-online.de/en/pbs/WE-UCF?&lt;/a&gt;&lt;p&gt;

&lt;/b&gt;Updated  by  Dan Xu 2014-07-11&lt;br&gt;
&lt;/b&gt;2014 (C) Wurth Elektronik</description>
<gates>
<gate name="G$1" symbol="CM2W-H_1" x="0" y="0"/>
</gates>
<devices>
<device name="" package="WE-UCF">
<connects>
<connect gate="G$1" pin="1" pad="1 2"/>
<connect gate="G$1" pin="2" pad="9 10"/>
<connect gate="G$1" pin="3" pad="6 7"/>
<connect gate="G$1" pin="4" pad="4 5"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
</devices>
</deviceset>
<deviceset name="WE-PBF" prefix="L" uservalue="yes">
<description>&lt;b&gt;Flat Wire High Current SMD Ferrite Bead
&lt;br&gt;
&lt;br&gt;
&lt;br&gt;&lt;b&gt; Characteristics
&lt;br&gt;
&lt;br&gt;&lt;/b&gt;&lt;/b&gt; Flat wire
&lt;br&gt;
&lt;br&gt; Suitable for applications with high currents up to 6 A
&lt;br&gt;
&lt;br&gt; Glued version: High mechanical stability
&lt;br&gt;
&lt;br&gt; Operating temperature: –55 ºC to +125 ºC
&lt;br&gt;
&lt;br&gt;
&lt;br&gt;&lt;b&gt; Applications
&lt;br&gt;
&lt;br&gt;&lt;/b&gt; Voltage supply for high load current
&lt;br&gt;
&lt;br&gt; Glued version: Especially for applications with permanent vibrations
&lt;br&gt;
&lt;br&gt;
&lt;br&gt;
&lt;br&gt;&lt;a href="&lt;br&gt;&lt;a href="http://katalog.we-online.de/media/images/eisos/FePBF_pf2.jpg" title="Enlarge picture"&gt;
&lt;img src="http://katalog.we-online.de/media/images/eisos/FePBF_pf2.jpg" width="320"&gt;&lt;/a&gt;&lt;p&gt;
Details see: &lt;a href="http://katalog.we-online.de/en/pbs/WE-PBF?"&gt;http://katalog.we-online.de/en/pbs/WE-PBF?&lt;/a&gt;&lt;p&gt;


Updated  by  Dan Xu 2014-07-08&lt;br&gt;
2014 (C) Wurth Elektronik</description>
<gates>
<gate name="G$1" symbol="L-1W" x="0" y="0"/>
</gates>
<devices>
<device name="_7427932" package="WE-PBF_7427932">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_7427930" package="WE-PBF_7427930">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_7427931" package="WE-PBF_7427931">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_74279390" package="WE-PBF_7427930">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_74279391" package="WE-PBF_7427931">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
<device name="_74279392" package="WE-PBF_7427932">
<connects>
<connect gate="G$1" pin="1" pad="1"/>
<connect gate="G$1" pin="2" pad="2"/>
</connects>
<technologies>
<technology name=""/>
</technologies>
</device>
</devices>
</deviceset>
</devicesets>
</library>
</libraries>
<attributes>
</attributes>
<variantdefs>
</variantdefs>
<classes>
<class number="0" name="default" width="0" drill="0">
</class>
</classes>
<parts>
<part name="C1" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1206"/>
<part name="C2" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1210"/>
<part name="C3" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1812"/>
<part name="C4" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_1808"/>
<part name="C5" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_2211"/>
<part name="C6" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1206"/>
<part name="C7" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1210"/>
<part name="C8" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1812"/>
<part name="C9" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_1808"/>
<part name="C10" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_2211"/>
<part name="C11" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1206"/>
<part name="C12" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1210"/>
<part name="C13" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1812"/>
<part name="C14" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_1808"/>
<part name="C15" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_2211"/>
<part name="C16" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1206"/>
<part name="C17" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1210"/>
<part name="C18" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1812"/>
<part name="C19" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_1808"/>
<part name="C20" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_2211"/>
<part name="C21" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1206"/>
<part name="C22" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1210"/>
<part name="C23" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1812"/>
<part name="C24" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_1808"/>
<part name="C25" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_2211"/>
<part name="C26" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1206"/>
<part name="C27" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1210"/>
<part name="C28" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSGP" device="_1812"/>
<part name="C29" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_1808"/>
<part name="C30" library="Wurth_Elektronik_Passive_Capacitors_rev15a" deviceset="WCAP-CSSA" device="_2211"/>
<part name="J1" library="Wurth_Elektronik_Electromechanic_Board_to_Board_Connectors_rev16a" deviceset="61300111121" device=""/>
<part name="J2" library="Wurth_Elektronik_Electromechanic_Board_to_Board_Connectors_rev16a" deviceset="61300111121" device=""/>
<part name="J3" library="Wurth_Elektronik_Electromechanic_Board_to_Board_Connectors_rev16a" deviceset="61300111121" device=""/>
<part name="J4" library="Wurth_Elektronik_Electromechanic_Board_to_Board_Connectors_rev16a" deviceset="61300111121" device=""/>
<part name="J5" library="Wurth_Elektronik_Electromechanic_Board_to_Board_Connectors_rev16a" deviceset="61300111121" device=""/>
<part name="GND1" library="supply1" deviceset="GND" device=""/>
<part name="GND2" library="supply1" deviceset="GND" device=""/>
<part name="L1" library="Wurth_Elektronik_Passive_rev16c" deviceset="WE-UCF_4TURNS" device=""/>
<part name="L2" library="Wurth_Elektronik_Passive_rev16c" deviceset="WE-UCF_4TURNS" device=""/>
<part name="L3" library="Wurth_Elektronik_Passive_rev16c" deviceset="WE-PBF" device="_74279392"/>
<part name="L4" library="Wurth_Elektronik_Passive_rev16c" deviceset="WE-PBF" device="_74279392"/>
<part name="L6" library="Wurth_Elektronik_Passive_rev16c" deviceset="WE-PBF" device="_7427931"/>
<part name="L7" library="Wurth_Elektronik_Passive_rev16c" deviceset="WE-PBF" device="_7427931"/>
</parts>
<sheets>
<sheet>
<plain>
</plain>
<instances>
<instance part="C1" gate="G$1" x="147.32" y="54.61" rot="MR0"/>
<instance part="C2" gate="G$1" x="147.32" y="54.61" rot="MR0"/>
<instance part="C3" gate="G$1" x="147.32" y="54.61" rot="MR0"/>
<instance part="C4" gate="G$1" x="147.32" y="54.61" rot="MR0"/>
<instance part="C5" gate="G$1" x="147.32" y="54.61" rot="MR0"/>
<instance part="C6" gate="G$1" x="120.65" y="54.61" rot="MR0"/>
<instance part="C7" gate="G$1" x="120.65" y="54.61" rot="MR0"/>
<instance part="C8" gate="G$1" x="120.65" y="54.61" rot="MR0"/>
<instance part="C9" gate="G$1" x="120.65" y="54.61" rot="MR0"/>
<instance part="C10" gate="G$1" x="120.65" y="54.61" rot="MR0"/>
<instance part="C11" gate="G$1" x="115.57" y="40.64" rot="MR0"/>
<instance part="C12" gate="G$1" x="115.57" y="40.64" rot="MR0"/>
<instance part="C13" gate="G$1" x="115.57" y="40.64" rot="MR0"/>
<instance part="C14" gate="G$1" x="115.57" y="40.64" rot="MR0"/>
<instance part="C15" gate="G$1" x="115.57" y="40.64" rot="MR0"/>
<instance part="C16" gate="G$1" x="109.22" y="40.64" rot="MR0"/>
<instance part="C17" gate="G$1" x="109.22" y="40.64" rot="MR0"/>
<instance part="C18" gate="G$1" x="109.22" y="40.64" rot="MR0"/>
<instance part="C19" gate="G$1" x="109.22" y="40.64" rot="MR0"/>
<instance part="C20" gate="G$1" x="109.22" y="40.64" rot="MR0"/>
<instance part="C21" gate="G$1" x="105.41" y="54.61" rot="MR0"/>
<instance part="C22" gate="G$1" x="105.41" y="54.61" rot="MR0"/>
<instance part="C23" gate="G$1" x="105.41" y="54.61" rot="MR0"/>
<instance part="C24" gate="G$1" x="105.41" y="54.61" rot="MR0"/>
<instance part="C25" gate="G$1" x="105.41" y="54.61" rot="MR0"/>
<instance part="C26" gate="G$1" x="68.58" y="54.61" rot="MR0"/>
<instance part="C27" gate="G$1" x="68.58" y="54.61" rot="MR0"/>
<instance part="C28" gate="G$1" x="68.58" y="54.61" rot="MR0"/>
<instance part="C29" gate="G$1" x="68.58" y="54.61" rot="MR0"/>
<instance part="C30" gate="G$1" x="68.58" y="54.61" rot="MR0"/>
<instance part="J1" gate="G$1" x="49.53" y="50.8" rot="MR0"/>
<instance part="J2" gate="G$1" x="49.53" y="60.96" rot="MR0"/>
<instance part="J3" gate="G$1" x="165.1" y="60.96" rot="MR180"/>
<instance part="J4" gate="G$1" x="165.1" y="50.8" rot="MR180"/>
<instance part="J5" gate="G$1" x="49.53" y="54.61" rot="MR0"/>
<instance part="GND1" gate="1" x="58.42" y="54.61" rot="MR270"/>
<instance part="GND2" gate="1" x="114.3" y="33.02" rot="MR0"/>
<instance part="L1" gate="G$1" x="134.62" y="55.88" rot="MR0"/>
<instance part="L2" gate="G$1" x="87.884" y="55.88" rot="MR0"/>
<instance part="L3" gate="G$1" x="134.62" y="43.18"/>
<instance part="L4" gate="G$1" x="134.62" y="68.58"/>
<instance part="L6" gate="G$1" x="134.62" y="76.2"/>
<instance part="L7" gate="G$1" x="134.62" y="35.56"/>
</instances>
<busses>
</busses>
<nets>
<net name="N$1" class="0">
<segment>
<pinref part="C1" gate="G$1" pin="1"/>
<pinref part="C5" gate="G$1" pin="1"/>
<pinref part="C2" gate="G$1" pin="1"/>
<pinref part="C2" gate="G$1" pin="1"/>
<pinref part="C3" gate="G$1" pin="1"/>
<pinref part="C4" gate="G$1" pin="1"/>
<junction x="147.32" y="52.07"/>
<junction x="147.32" y="52.07"/>
<junction x="147.32" y="52.07"/>
<wire x1="142.24" y1="50.8" x2="147.32" y2="50.8" width="0.4064" layer="91"/>
<wire x1="147.32" y1="52.07" x2="147.32" y2="50.8" width="0.4064" layer="91"/>
<pinref part="L1" gate="G$1" pin="4"/>
<pinref part="J4" gate="G$1" pin="1"/>
<wire x1="160.02" y1="50.8" x2="147.32" y2="50.8" width="0.4064" layer="91"/>
<junction x="147.32" y="50.8"/>
<pinref part="L3" gate="G$1" pin="2"/>
<wire x1="142.24" y1="43.18" x2="142.24" y2="50.8" width="0.4064" layer="91"/>
<junction x="142.24" y="50.8"/>
<pinref part="L7" gate="G$1" pin="2"/>
<wire x1="142.24" y1="35.56" x2="142.24" y2="43.18" width="0.4064" layer="91"/>
<junction x="142.24" y="43.18"/>
</segment>
</net>
<net name="N$2" class="0">
<segment>
<pinref part="C1" gate="G$1" pin="2"/>
<pinref part="C5" gate="G$1" pin="2"/>
<pinref part="C2" gate="G$1" pin="2"/>
<pinref part="C2" gate="G$1" pin="2"/>
<pinref part="C3" gate="G$1" pin="2"/>
<pinref part="C4" gate="G$1" pin="2"/>
<junction x="147.32" y="59.69"/>
<junction x="147.32" y="59.69"/>
<junction x="147.32" y="59.69"/>
<wire x1="142.24" y1="60.96" x2="147.32" y2="60.96" width="0.4064" layer="91"/>
<wire x1="147.32" y1="59.69" x2="147.32" y2="60.96" width="0.4064" layer="91"/>
<pinref part="L1" gate="G$1" pin="1"/>
<pinref part="J3" gate="G$1" pin="1"/>
<wire x1="147.32" y1="60.96" x2="160.02" y2="60.96" width="0.4064" layer="91"/>
<junction x="147.32" y="60.96"/>
<pinref part="L4" gate="G$1" pin="2"/>
<wire x1="142.24" y1="68.58" x2="142.24" y2="60.96" width="0.4064" layer="91"/>
<junction x="142.24" y="60.96"/>
<pinref part="L6" gate="G$1" pin="2"/>
<wire x1="142.24" y1="68.58" x2="142.24" y2="76.2" width="0.4064" layer="91"/>
<junction x="142.24" y="68.58"/>
</segment>
</net>
<net name="N$6" class="0">
<segment>
<pinref part="C11" gate="G$1" pin="2"/>
<pinref part="C15" gate="G$1" pin="2"/>
<pinref part="C12" gate="G$1" pin="2"/>
<pinref part="C12" gate="G$1" pin="2"/>
<pinref part="C13" gate="G$1" pin="2"/>
<pinref part="C14" gate="G$1" pin="2"/>
<junction x="115.57" y="45.72"/>
<junction x="115.57" y="45.72"/>
<junction x="115.57" y="45.72"/>
<pinref part="C21" gate="G$1" pin="2"/>
<pinref part="C25" gate="G$1" pin="2"/>
<pinref part="C22" gate="G$1" pin="2"/>
<pinref part="C22" gate="G$1" pin="2"/>
<pinref part="C23" gate="G$1" pin="2"/>
<pinref part="C24" gate="G$1" pin="2"/>
<junction x="105.41" y="59.69"/>
<junction x="105.41" y="59.69"/>
<junction x="105.41" y="59.69"/>
<pinref part="C6" gate="G$1" pin="2"/>
<pinref part="C10" gate="G$1" pin="2"/>
<pinref part="C7" gate="G$1" pin="2"/>
<pinref part="C7" gate="G$1" pin="2"/>
<pinref part="C8" gate="G$1" pin="2"/>
<pinref part="C9" gate="G$1" pin="2"/>
<junction x="120.65" y="59.69"/>
<junction x="120.65" y="59.69"/>
<junction x="120.65" y="59.69"/>
<wire x1="127" y1="60.96" x2="120.65" y2="60.96" width="0.4064" layer="91"/>
<wire x1="120.65" y1="60.96" x2="115.57" y2="60.96" width="0.4064" layer="91"/>
<wire x1="115.57" y1="60.96" x2="105.41" y2="60.96" width="0.4064" layer="91"/>
<wire x1="95.504" y1="60.96" x2="105.41" y2="60.96" width="0.4064" layer="91"/>
<wire x1="115.57" y1="60.96" x2="115.57" y2="45.72" width="0.4064" layer="91"/>
<junction x="115.57" y="60.96"/>
<wire x1="120.65" y1="59.69" x2="120.65" y2="60.96" width="0.4064" layer="91"/>
<junction x="120.65" y="60.96"/>
<wire x1="105.41" y1="59.69" x2="105.41" y2="60.96" width="0.4064" layer="91"/>
<junction x="105.41" y="60.96"/>
<junction x="115.57" y="45.72"/>
<junction x="115.57" y="45.72"/>
<pinref part="L1" gate="G$1" pin="2"/>
<pinref part="L2" gate="G$1" pin="1"/>
<junction x="95.504" y="60.96"/>
<pinref part="L4" gate="G$1" pin="1"/>
<wire x1="127" y1="68.58" x2="127" y2="60.96" width="0.4064" layer="91"/>
<junction x="127" y="60.96"/>
<pinref part="L6" gate="G$1" pin="1"/>
<wire x1="127" y1="68.58" x2="127" y2="76.2" width="0.4064" layer="91"/>
<junction x="127" y="68.58"/>
</segment>
</net>
<net name="N$9" class="0">
<segment>
<pinref part="C21" gate="G$1" pin="1"/>
<pinref part="C25" gate="G$1" pin="1"/>
<pinref part="C22" gate="G$1" pin="1"/>
<pinref part="C22" gate="G$1" pin="1"/>
<pinref part="C23" gate="G$1" pin="1"/>
<pinref part="C24" gate="G$1" pin="1"/>
<junction x="105.41" y="52.07"/>
<junction x="105.41" y="52.07"/>
<junction x="105.41" y="52.07"/>
<pinref part="C6" gate="G$1" pin="1"/>
<pinref part="C10" gate="G$1" pin="1"/>
<pinref part="C7" gate="G$1" pin="1"/>
<pinref part="C7" gate="G$1" pin="1"/>
<pinref part="C8" gate="G$1" pin="1"/>
<pinref part="C9" gate="G$1" pin="1"/>
<junction x="120.65" y="52.07"/>
<junction x="120.65" y="52.07"/>
<junction x="120.65" y="52.07"/>
<pinref part="C16" gate="G$1" pin="2"/>
<pinref part="C20" gate="G$1" pin="2"/>
<pinref part="C17" gate="G$1" pin="2"/>
<pinref part="C17" gate="G$1" pin="2"/>
<pinref part="C18" gate="G$1" pin="2"/>
<pinref part="C19" gate="G$1" pin="2"/>
<junction x="109.22" y="45.72"/>
<junction x="109.22" y="45.72"/>
<junction x="109.22" y="45.72"/>
<wire x1="127" y1="50.8" x2="120.65" y2="50.8" width="0.4064" layer="91"/>
<wire x1="120.65" y1="50.8" x2="109.22" y2="50.8" width="0.4064" layer="91"/>
<wire x1="109.22" y1="50.8" x2="105.41" y2="50.8" width="0.4064" layer="91"/>
<wire x1="95.504" y1="50.8" x2="105.41" y2="50.8" width="0.4064" layer="91"/>
<wire x1="109.22" y1="45.72" x2="109.22" y2="50.8" width="0.4064" layer="91"/>
<junction x="109.22" y="50.8"/>
<wire x1="120.65" y1="52.07" x2="120.65" y2="50.8" width="0.4064" layer="91"/>
<junction x="120.65" y="50.8"/>
<wire x1="105.41" y1="52.07" x2="105.41" y2="50.8" width="0.4064" layer="91"/>
<junction x="105.41" y="50.8"/>
<junction x="109.22" y="45.72"/>
<junction x="109.22" y="45.72"/>
<junction x="109.22" y="45.72"/>
<junction x="109.22" y="45.72"/>
<junction x="109.22" y="45.72"/>
<pinref part="L1" gate="G$1" pin="3"/>
<pinref part="L2" gate="G$1" pin="4"/>
<junction x="95.504" y="50.8"/>
<pinref part="L3" gate="G$1" pin="1"/>
<wire x1="127" y1="43.18" x2="127" y2="50.8" width="0.4064" layer="91"/>
<junction x="127" y="50.8"/>
<pinref part="L7" gate="G$1" pin="1"/>
<wire x1="127" y1="43.18" x2="127" y2="35.56" width="0.4064" layer="91"/>
<junction x="127" y="43.18"/>
</segment>
</net>
<net name="N$11" class="0">
<segment>
<pinref part="C26" gate="G$1" pin="1"/>
<pinref part="C30" gate="G$1" pin="1"/>
<pinref part="C27" gate="G$1" pin="1"/>
<pinref part="C27" gate="G$1" pin="1"/>
<pinref part="C28" gate="G$1" pin="1"/>
<pinref part="C29" gate="G$1" pin="1"/>
<junction x="68.58" y="52.07"/>
<junction x="68.58" y="52.07"/>
<junction x="68.58" y="52.07"/>
<wire x1="80.264" y1="50.8" x2="68.58" y2="50.8" width="0.4064" layer="91"/>
<wire x1="68.58" y1="52.07" x2="68.58" y2="50.8" width="0.4064" layer="91"/>
<pinref part="L2" gate="G$1" pin="3"/>
<pinref part="J1" gate="G$1" pin="1"/>
<wire x1="54.61" y1="50.8" x2="68.58" y2="50.8" width="0.4064" layer="91"/>
</segment>
</net>
<net name="N$12" class="0">
<segment>
<pinref part="C26" gate="G$1" pin="2"/>
<pinref part="C30" gate="G$1" pin="2"/>
<pinref part="C27" gate="G$1" pin="2"/>
<pinref part="C27" gate="G$1" pin="2"/>
<pinref part="C28" gate="G$1" pin="2"/>
<pinref part="C29" gate="G$1" pin="2"/>
<junction x="68.58" y="59.69"/>
<junction x="68.58" y="59.69"/>
<junction x="68.58" y="59.69"/>
<wire x1="80.264" y1="60.96" x2="68.58" y2="60.96" width="0.4064" layer="91"/>
<wire x1="68.58" y1="59.69" x2="68.58" y2="60.96" width="0.4064" layer="91"/>
<pinref part="L2" gate="G$1" pin="2"/>
<wire x1="68.58" y1="60.96" x2="54.61" y2="60.96" width="0.4064" layer="91"/>
<pinref part="J2" gate="G$1" pin="1"/>
</segment>
</net>
<net name="GND" class="0">
<segment>
<pinref part="GND1" gate="1" pin="GND"/>
<pinref part="J5" gate="G$1" pin="1"/>
<wire x1="55.88" y1="54.61" x2="54.61" y2="54.61" width="0.1524" layer="91"/>
</segment>
<segment>
<pinref part="C11" gate="G$1" pin="1"/>
<pinref part="C15" gate="G$1" pin="1"/>
<pinref part="C12" gate="G$1" pin="1"/>
<pinref part="C12" gate="G$1" pin="1"/>
<pinref part="C13" gate="G$1" pin="1"/>
<pinref part="C14" gate="G$1" pin="1"/>
<junction x="115.57" y="38.1"/>
<junction x="115.57" y="38.1"/>
<junction x="115.57" y="38.1"/>
<pinref part="C16" gate="G$1" pin="1"/>
<pinref part="C20" gate="G$1" pin="1"/>
<pinref part="C17" gate="G$1" pin="1"/>
<pinref part="C17" gate="G$1" pin="1"/>
<pinref part="C18" gate="G$1" pin="1"/>
<pinref part="C19" gate="G$1" pin="1"/>
<junction x="109.22" y="38.1"/>
<junction x="109.22" y="38.1"/>
<junction x="109.22" y="38.1"/>
<pinref part="GND2" gate="1" pin="GND"/>
<wire x1="115.57" y1="38.1" x2="109.22" y2="38.1" width="0.4064" layer="91"/>
<wire x1="114.3" y1="35.56" x2="109.22" y2="38.1" width="0.4064" layer="91"/>
<junction x="109.22" y="38.1"/>
<junction x="115.57" y="38.1"/>
<junction x="115.57" y="38.1"/>
<junction x="115.57" y="38.1"/>
<junction x="115.57" y="38.1"/>
<junction x="109.22" y="38.1"/>
<junction x="109.22" y="38.1"/>
<junction x="109.22" y="38.1"/>
<junction x="109.22" y="38.1"/>
<junction x="109.22" y="38.1"/>
</segment>
</net>
<net name="N$3" class="0">
<segment>
<junction x="68.58" y="60.96"/>
</segment>
</net>
<net name="N$4" class="0">
<segment>
<junction x="68.58" y="50.8"/>
</segment>
</net>
</nets>
</sheet>
</sheets>
</schematic>
</drawing>
</eagle>
