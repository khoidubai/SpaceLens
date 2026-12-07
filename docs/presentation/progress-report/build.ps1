$ErrorActionPreference='Stop'
$dir=Join-Path $PSScriptRoot '.'
$data=Get-Content (Join-Path $dir 'deck-content.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$original='C:\Users\1234\Downloads\ABC Lab_Template.potx'
$hash=(Get-FileHash -LiteralPath $original).Hash
$pp=New-Object -ComObject PowerPoint.Application
$p=$pp.Presentations.Open($original,-1,-1,0)
# Duplicate the actual supplied body slide, preserving its master and layout.
while($p.Slides.Count -lt $data.Count){$d=$p.Slides.Item(2).Duplicate();$d.Item(1).MoveTo($p.Slides.Count)}
# Replace the two supplied blank examples with copies of the original body layout.
for($i=4;$i -ge 3;$i--){$p.Slides.Item($i).Delete();$d=$p.Slides.Item(2).Duplicate();$d.Item(1).MoveTo($i)}
function TextBox($slide,$text,$x,$y,$w,$h,$size=20){
 $box=$slide.Shapes.AddTextbox(1,$x,$y,$w,$h);$box.TextFrame.MarginLeft=0;$box.TextFrame.MarginRight=0
 $box.TextFrame.TextRange.Text=$text;$box.TextFrame.TextRange.Font.Name='Times New Roman';$box.TextFrame.TextRange.Font.Size=$size
 $box.TextFrame.TextRange.Font.Color.RGB=0;$box.TextFrame.WordWrap=-1
 return $box
}
function Picture($slide,$name,$x,$y,$w,$h){
 $pic=$slide.Shapes.AddPicture((Join-Path $dir $name),0,-1,$x,$y,-1,-1)
 $factor=[Math]::Min($w/$pic.Width,$h/$pic.Height);$ow=[double]$pic.Width;$oh=[double]$pic.Height;$pic.LockAspectRatio=0;$pic.Width=[single]($ow*$factor);$pic.Height=[single]($oh*$factor)
 $pic.Left=[single]($x+($w-[double]$pic.Width)/2);$pic.Top=[single]($y+($h-[double]$pic.Height)/2)
}
$fit=@()
for($idx=1;$idx -le $data.Count;$idx++){
 $s=$p.Slides.Item($idx);$c=$data[$idx-1]
 $s.Shapes.Title.TextFrame.TextRange.Text=$c.title
 if($idx -eq 1){
  $lines=$c.body -split "`n"
  $s.Shapes.Item(2).TextFrame.TextRange.Text=$lines[0]+"`r"+$lines[1]
  $s.Shapes.Item(2).TextFrame.TextRange.Font.Size=28
  $u=TextBox $s $lines[2] 120.4778 240 546 30 22;$u.TextFrame.TextRange.ParagraphFormat.Alignment=2;$u.TextFrame.TextRange.Font.Color.RGB=8421504
  $dt=TextBox $s $lines[3] 75 275 630 30 22;$dt.TextFrame.TextRange.ParagraphFormat.Alignment=2;$dt.TextFrame.TextRange.Font.Color.RGB=8421504
 }else{
  # Keep source title typography and logo positions. Use its empty body area.
  for($n=$s.Shapes.Count;$n -ge 1;$n--){$sh=$s.Shapes.Item($n);if($sh.Name -like '*Content Placeholder*'){$sh.Delete()}}
  foreach($sh in $s.Shapes){if($sh.Name -like '*Slide Number*'){$sh.TextFrame.TextRange.Text=[string]$idx}}
  if($c.table){
   [void](TextBox $s 'RTX 4060 Laptop 8 GB, Windows, torch 2.7.1+cu128' 44 58 690 26 17)
   $nr=$c.table.Count;$nc=$c.table[0].Count;$tab=$s.Shapes.AddTable($nr,$nc,44,100,692,260).Table
   for($r=1;$r -le $nr;$r++){for($col=1;$col -le $nc;$col++){
    $cell=$tab.Cell($r,$col).Shape;$cell.TextFrame.TextRange.Text=[string]$c.table[$r-1][$col-1]
    $cell.TextFrame.TextRange.Font.Name='Times New Roman';$cell.TextFrame.TextRange.Font.Size=20
    $cell.TextFrame.TextRange.Font.Color.RGB=0;$cell.Fill.ForeColor.RGB=16777215
    if($r -eq 1){$cell.Fill.ForeColor.RGB=52377;$cell.TextFrame.TextRange.Font.Bold=-1}
   }}
   [void](TextBox $s 'Same Desk pair, 280 px long edge, 3 warm repeats after 1 warmup' 45 380 690 28 17)
   [void](TextBox $s 'Efficiency measurements only. Reference accuracy remains unavailable.' 45 414 690 28 17)
  }elseif($idx -eq 15){ Picture $s $c.images[0] 44 65 690 390
  }elseif($idx -eq 4){
   $steps=@('RGB inputs','Model adapter','Geometry','Evaluation','Three.js','3D outputs')
   for($k=0;$k -lt 6;$k++){
    $x=48+($k%3)*235;$y=100+[Math]::Floor($k/3)*150
    $box=$s.Shapes.AddShape(1,$x,$y,210,62);$box.Fill.ForeColor.RGB=52377;$box.Line.ForeColor.RGB=0
    $box.TextFrame.TextRange.Text=$steps[$k];$box.TextFrame.TextRange.Font.Name='Times New Roman';$box.TextFrame.TextRange.Font.Size=24;$box.TextFrame.TextRange.Font.Color.RGB=0
    if($k -lt 2){$a=$s.Shapes.AddConnector(1,$x+210,$y+31,$x+235,$y+31);$a.Line.EndArrowheadStyle=3};if($k -ge 4){$a=$s.Shapes.AddConnector(1,$x,$y+31,$x-25,$y+31);$a.Line.EndArrowheadStyle=3};if($k -eq 2){$a=$s.Shapes.AddConnector(1,$x+105,$y+62,$x+105,$y+150);$a.Line.EndArrowheadStyle=3}
   }
   [void](TextBox $s 'Sequential GPU workers preserve raw predictions and measured run metadata' 48 390 680 60 22)
  }elseif($idx -eq 7){
   $labels=@('Original RGB','Estimated depth','Point cloud','Original mesh')
   for($k=0;$k -lt 4;$k++){$x=44+($k%2)*354;$y=64+[Math]::Floor($k/2)*202;[void](TextBox $s $labels[$k] $x $y 335 26 20);Picture $s $c.images[$k] $x ($y+28) 335 164}
  }elseif($idx -eq 8){
   $labels=@('Original mesh','Refined mesh','TSDF fusion')
   for($k=0;$k -lt 3;$k++){$x=42+$k*235;[void](TextBox $s $labels[$k] $x 80 220 28 21);Picture $s $c.images[$k] $x 115 220 225}
   [void](TextBox $s $c.body 44 365 690 76 22)
  }elseif($c.images.Count -gt 0){
   if($idx -eq 6){[void](TextBox $s $c.body 44 65 690 65 22);Picture $s $c.images[0] 44 143 690 155;Picture $s $c.images[1] 170 307 450 160}
   elseif($idx -eq 5){[void](TextBox $s $c.body 44 78 690 200 28);Picture $s $c.images[0] 44 310 690 120;[void](TextBox $s 'Blocked: VGGT-Omega access and LoopVGGT backbone compatibility' 44 443 690 28 17)}
   elseif($idx -eq 13){[void](TextBox $s $c.body 44 78 420 330 25);Picture $s $c.images[0] 478 105 255 270}
   elseif($idx -eq 12){[void](TextBox $s $c.body 44 70 690 150 26);[void](TextBox $s 'Ordered inputs and SHA identities' 44 260 330 28 18);Picture $s 'figures/dataset-ui.png' 44 295 330 150;[void](TextBox $s 'Reopen and export saved experiments' 400 260 335 28 18);Picture $s $c.images[0] 400 295 335 150}
   elseif($idx -eq 9){[void](TextBox $s $c.body 44 70 690 108 24);Picture $s $c.images[0] 44 215 690 210}
   else{[void](TextBox $s $c.body 44 70 690 190 26);Picture $s $c.images[0] 44 285 690 170}
  }else{[void](TextBox $s $c.body 44 82 690 350 28)}

 }
 $s.NotesPage.Shapes.Placeholders.Item(2).TextFrame.TextRange.Text="Notes`r$($c.notes)`r`rSources`r$($c.source)"
 foreach($sh in $s.Shapes){if($sh.HasTextFrame -and $sh.TextFrame.HasText){if($sh.TextFrame.TextRange.BoundHeight -gt $sh.Height+3){$fit+=@{slide=$idx;name=$sh.Name;bound=$sh.TextFrame.TextRange.BoundHeight;height=$sh.Height}}}}
}
$p.SaveAs((Join-Path $dir 'SpaceLens_Progress_Report.pptx'),24)
$p.SaveAs((Join-Path $dir 'SpaceLens_Progress_Report.pdf'),32)
for($i=1;$i -le $p.Slides.Count;$i++){$p.Slides.Item($i).Export((Join-Path $dir ('rendered/slide-{0:D2}.png' -f $i)),'PNG',1300,900)}
$p.Close()
if((Get-FileHash -LiteralPath $original).Hash -ne $hash){throw 'Original template changed'}
@{slides=$data.Count;original_template_sha256=$hash;original_unchanged=$true;overflow_candidates=$fit} | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $dir 'validation.json') -Encoding UTF8
