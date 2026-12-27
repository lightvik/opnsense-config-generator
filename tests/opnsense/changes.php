<?php

/* Reports every value of the first file which is missing or different in the second one. */

function compare($before, $after, $path)
{
    if ($after === null) {
        echo "$path disappeared\n";
        return;
    }
    if (count($before->children()) == 0 && trim((string)$before) !== trim((string)$after)) {
        echo "$path: '$before' became '$after'\n";
    }
    $seen = [];
    foreach ($before->children() as $name => $child) {
        $uuid = (string)$child['uuid'];
        $index = $seen[$name] = ($seen[$name] ?? -1) + 1;
        $match = null;
        foreach ($after->$name as $candidate) {
            if ($uuid !== '' ? (string)$candidate['uuid'] === $uuid : $index-- === 0) {
                $match = $candidate;
                break;
            }
        }
        compare($child, $match, "$path/$name" . ($uuid !== '' ? "[$uuid]" : ''));
    }
}

$before = simplexml_load_file($argv[1]);
unset($before->revision);
compare($before, simplexml_load_file($argv[2]), '');
